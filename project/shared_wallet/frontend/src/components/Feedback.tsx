import { formatRupees } from "../lib/money";

// tiny building blocks used on many screens (react doc 01 section 3: components and props)

// a red box with an error message; draws nothing when there is no error (react doc 01 section 6)
export function ErrorBox({ message }: { message: string | null | undefined }) {
  if (!message) return null;
  return <p className="error">{message}</p>;
}

// an amount coloured green when positive, red when negative
export function Money({ paise, signed = false }: { paise: number; signed?: boolean }) {
  const tone = !signed || paise === 0 ? "" : paise > 0 ? "positive" : "negative";
  return <span className={`money ${tone}`}>{(signed && paise > 0 ? "+" : "") + formatRupees(paise)}</span>;
}

// "you are owed ₹X" / "you owe ₹X" / "you're even", the words doc 1 uses for a balance
export function BalanceText({ paise }: { paise: number }) {
  if (paise === 0) return <span className="muted">you're even</span>;
  return paise > 0 ? <span>you are owed <Money paise={paise} signed /></span> : <span>you owe <Money paise={-paise} /></span>;
}

// a bar that fills to percent; orange from 80%, red from 100% (doc 1 section 10)
export function BudgetBar({ percent }: { percent: number }) {
  const level = percent >= 100 ? "over" : percent >= 80 ? "warn" : "";
  return (
    <div className="bar">
      <div className={`bar-fill ${level}`} style={{ width: `${Math.min(percent, 100)}%` }} />
    </div>
  );
}

// page numbers under a long list
export function Pager({ page, total, pageSize, onPage }: { page: number; total: number; pageSize: number; onPage: (page: number) => void }) {
  const pages = Math.max(1, Math.ceil(total / pageSize));
  return (
    <div className="pager">
      <button disabled={page <= 1} onClick={() => onPage(page - 1)}>Previous</button>
      <span>Page {page} of {pages} ({total} in all)</span>
      <button disabled={page >= pages} onClick={() => onPage(page + 1)}>Next</button>
    </div>
  );
}
