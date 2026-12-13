from datetime import datetime

from app.schemas.common import Schema


class ImportOut(Schema):
    """ one statement upload and its result """

    id: int
    filename: str
    status: str
    total_rows: int
    added: int
    skipped: int
    problems: list[dict]
    uploaded_by_id: int
    created_at: datetime
    finished_at: datetime | None


class ActivityOut(Schema):
    """ one line of the activity history """

    id: int
    actor_id: int | None
    actor_name: str
    action: str
    entity_type: str
    entity_id: int | None
    summary: str
    changes: dict
    created_at: datetime


class NotificationOut(Schema):
    """ one notification under the bell """

    id: int
    wallet_id: int | None
    kind: str
    message: str
    link: str
    read: bool
    created_at: datetime


class NotificationsOut(Schema):
    """ the bell's list plus the unread count """

    items: list[NotificationOut]
    unread: int


class CategoryTotal(Schema):
    """ one category in the monthly report """

    category_id: int
    name: str
    spent_paise: int
    limit_paise: int | None
    percent: int | None


class PersonTotal(Schema):
    """ one person in the monthly report: what they paid vs their share """

    user_id: int
    name: str
    paid_paise: int
    share_paise: int
    difference_paise: int


class MonthlyReport(Schema):
    """ the monthly report screen """

    month: str
    total_paise: int
    expense_count: int
    by_category: list[CategoryTotal]
    by_person: list[PersonTotal]
