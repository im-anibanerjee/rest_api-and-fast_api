import csv
import io
import logging
from datetime import UTC, date, datetime

import openpyxl

from app.config import settings
from app.core.deps import WalletAccess
from app.core.errors import RuleBroken
from app.core.realtime import manager
from app.database import SessionLocal
from app.domain.money import MAX_AMOUNT_PAISE, rupees_to_paise
from app.domain.roles import Role
from app.domain.splits import ShareInput, SplitType, compute_shares
from app.models import Expense, ExpenseShare, ImportJob
from app.repositories.categories import CategoryRepository
from app.repositories.expenses import ExpenseRepository
from app.repositories.history import ImportRepository
from app.repositories.users import UserRepository
from app.repositories.wallets import WalletRepository
from app.schemas.misc import ImportOut
from app.services.base import BaseService, ensure_open, require_money_role
from app.services.budgets import check_budget

log = logging.getLogger("shared_wallet")
REQUIRED = {"date", "description", "amount"}
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y")


class BadFile(Exception):
    """ the whole file can't be used (wrong columns, too many rows, unreadable) """


def read_rows(filename: str, content: bytes) -> list[dict]:
    """ csv or xlsx -> a list of {column name in lower case: value}, empty rows dropped """
    if filename.lower().endswith(".csv"):
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise BadFile("the file is not UTF-8 text")
        reader = csv.reader(io.StringIO(text))
        table = [row for row in reader]
    else:
        try:
            sheet = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True).active
        except Exception:
            raise BadFile("the file is not a readable Excel workbook")
        table = [list(row) for row in sheet.iter_rows(values_only=True)]
    if not table:
        raise BadFile("the file is empty")
    header = [str(h).strip().lower() if h is not None else "" for h in table[0]]
    missing = REQUIRED - set(header)
    if missing:
        raise BadFile("missing columns: " + ", ".join(sorted(missing)))
    rows = [dict(zip(header, row)) for row in table[1:] if any(v not in (None, "") for v in row)]
    if len(rows) > settings.max_import_rows:
        raise BadFile(f"more than {settings.max_import_rows} rows")
    return rows


def parse_date(value) -> date:
    """ an excel date, or text as 2027-01-31, 31/01/2027 or 31-01-2027 """
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(str(value).strip(), fmt).date()
        except ValueError:
            pass
    raise ValueError("unreadable date")


def parse_amount(value) -> int:
    """ an excel number or text like "1,250.50" -> paise; must be positive """
    try:
        paise = rupees_to_paise(str(value))
    except Exception:
        raise ValueError("amount is not a number")
    if paise <= 0:
        raise ValueError("amount is not a positive number")
    if paise > MAX_AMOUNT_PAISE:
        raise ValueError("amount is more than ₹10,00,000")
    return paise


class ImportService(BaseService):
    """ bank statement uploads: saved at once, processed in the background """

    def __init__(self, db):
        super().__init__(db)
        self.imports = ImportRepository(db)

    async def for_wallet(self, access: WalletAccess) -> list[ImportOut]:
        """ past imports with their results """
        return [ImportOut.model_validate(job) for job in await self.imports.for_wallet(access.wallet.id)]

    async def start(self, access: WalletAccess, filename: str, content: bytes) -> ImportOut:
        """ checks the file type and size, saves it, and answers straight away; processing happens after the response """
        require_money_role(access, "import statements")
        ensure_open(access)
        if not filename.lower().endswith((".csv", ".xlsx")):
            raise RuleBroken("Only .csv and .xlsx files can be imported")
        if not content:
            raise RuleBroken("The file is empty")
        if len(content) > settings.max_import_bytes:
            raise RuleBroken("The file is larger than 1 MB")
        job = ImportJob(wallet_id=access.wallet.id, uploaded_by_id=access.user.id, filename=filename, content=content)
        self.imports.add(job)
        await self.db.flush()
        self.record(access.wallet.id, access.user.id, "import.started", "import", job.id, f"{access.user.display_name} started importing {filename}")
        await self.commit()
        return ImportOut.model_validate(job)

    async def process(self, job_id: int, today: date) -> None:
        """ turns each good row into an expense; one transaction, so a crash adds nothing """
        job = await self.imports.get(job_id)
        try:
            await self._process(job, today)
        except Exception as exc:
            log.exception("import %s failed", job_id)
            await self.db.rollback()
            self._outbox.clear()
            job = await self.imports.get(job_id)
            job.status, job.problems, job.finished_at = "failed", [{"row": 0, "reason": str(exc) if isinstance(exc, BadFile) else "unexpected error"}], datetime.now(UTC)
            self.notify([job.uploaded_by_id], job.wallet_id, "import_failed", f"Import of {job.filename} failed: {job.problems[0]['reason']}",
                        f"/wallets/{job.wallet_id}/import")
            self.broadcast(job.wallet_id, {"type": "import_finished", "import_id": job.id, "status": "failed"})
            await self.commit()

    async def _process(self, job: ImportJob, today: date) -> None:
        """ the row loop; raises BadFile for a file that can't be used at all """
        job.status = "running"
        rows = read_rows(job.filename, job.content)
        job.total_rows = len(rows)
        wallet_id, payer = job.wallet_id, job.uploaded_by_id
        roles = await WalletRepository(self.db).roles(wallet_id)
        if roles.get(payer) not in (Role.OWNER, Role.MEMBER):
            raise BadFile("the uploader is no longer an owner or member")
        people = await WalletRepository(self.db).money_member_ids(wallet_id)
        categories = {c.name.lower(): c for c in await CategoryRepository(self.db).for_wallet(wallet_id) if not c.hidden}
        fallback = categories.get("other") or next(iter(categories.values()), None)
        if fallback is None:
            raise BadFile("the wallet has no visible category")
        expenses = ExpenseRepository(self.db)
        seen: set[tuple] = set()
        problems: list[dict] = []
        touched: set[tuple[int, date]] = set()

        for number, row in enumerate(rows, start=2):
            try:
                when = parse_date(row.get("date"))
                if when > today:
                    raise ValueError("date is in the future")
                description = str(row.get("description") or "").strip()
                if not description:
                    raise ValueError("empty description")
                if len(description) > 100:
                    raise ValueError("description is longer than 100 characters")
                amount = parse_amount(row.get("amount"))
                key = (when, amount, description.lower())
                if key in seen or await expenses.is_duplicate(wallet_id, when, amount, description):
                    raise ValueError("duplicate")
            except ValueError as exc:
                problems.append({"row": number, "reason": str(exc)})
            else:
                seen.add(key)
                category = categories.get(str(row.get("category") or "").strip().lower(), fallback)
                split = compute_shares(amount, SplitType.EQUAL, [ShareInput(uid) for uid in people], payer)
                expenses.add(Expense(wallet_id=wallet_id, description=description, amount_paise=amount, expense_date=when,
                                     category_id=category.id, paid_by_id=payer, split_type=SplitType.EQUAL, created_by_id=payer,
                                     import_id=job.id, shares=[ExpenseShare(user_id=uid, value=0, share_paise=split[uid]) for uid in people]))
                touched.add((category.id, when.replace(day=1)))
                # flushing lets the duplicate check see rows added earlier in this same file
                await self.db.flush()
            if (number - 1) % 10 == 0 or number - 1 == len(rows):
                # progress is not saved data, so it goes out at once rather than after commit
                await manager.to_wallet(wallet_id, {"type": "import_progress", "import_id": job.id, "row": number - 1, "total": len(rows)})

        job.added = len(rows) - len(problems)
        job.skipped = len(problems)
        job.problems = problems
        job.status = "done"
        job.finished_at = datetime.now(UTC)
        uploader = (await UserRepository(self.db).names({payer}))[payer]
        summary = f"{uploader} imported {job.filename}: {job.added} added, {job.skipped} skipped"
        self.record(wallet_id, payer, "import.finished", "import", job.id, summary)
        for category_id, month in touched:
            await check_budget(self, wallet_id, category_id, month)
        self.notify([payer], wallet_id, "import_done", summary, f"/wallets/{wallet_id}/import")
        self.broadcast(wallet_id, {"type": "import_finished", "import_id": job.id, "status": "done", "added": job.added})
        await self.commit()
        log.info("import %s: %s rows, %s added", job.id, len(rows), job.added)


async def run_import(job_id: int, today: date) -> None:
    """ the background task: its own session, because the request's session is closed by now """
    async with SessionLocal() as db:
        await ImportService(db).process(job_id, today)
