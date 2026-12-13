import { useState, type FormEvent } from "react";
import { Link, useSearchParams } from "react-router-dom";

import { api, type ExpenseFilters } from "../api/endpoints";
import { ErrorBox, Money, Pager } from "../components/Feedback";
import { useLoad } from "../hooks/useLoad";
import { formatDate } from "../lib/dates";
import { rupeesToPaise } from "../lib/money";
import { useWallet } from "./WalletLayout";

const FIELDS = ["date_from", "date_to", "category_id", "paid_by_id", "amount_min", "amount_max", "q", "include_deleted"] as const;

// screen 5: every expense, filtered, 20 per page (doc 1 section 16)
export function ExpensesPage() {
  const { wallet, members, categories, version, canMoney } = useWallet();
  // the filters live in the url (?q=milk&page=2), so a refresh or a shared link keeps them (react doc 04 section 7)
  const [params, setParams] = useSearchParams();
  const page = Number(params.get("page") ?? 1);
  // the boxes' text before "Search" is pressed
  const [draft, setDraft] = useState<Record<string, string>>(() => Object.fromEntries(FIELDS.map((f) => [f, params.get(f) ?? ""])));

  // the url's text turned into the api's filter object; amounts typed in rupees become paise
  const filters: ExpenseFilters = {
    date_from: params.get("date_from") ?? undefined,
    date_to: params.get("date_to") ?? undefined,
    category_id: Number(params.get("category_id")) || undefined,
    paid_by_id: Number(params.get("paid_by_id")) || undefined,
    amount_min: rupeesToPaise(params.get("amount_min") ?? "") ?? undefined,
    amount_max: rupeesToPaise(params.get("amount_max") ?? "") ?? undefined,
    q: params.get("q") ?? undefined,
    include_deleted: params.get("include_deleted") === "true",
  };
  const { data, error } = useLoad(() => api.expenses(wallet.id, filters, page), [wallet.id, params.toString(), version]);

  const search = (event: FormEvent) => {
    event.preventDefault();
    const next = Object.fromEntries(Object.entries(draft).filter(([, value]) => value !== "" && value !== "false"));
    setParams(next);
  };
  const set = (name: string, value: string) => setDraft({ ...draft, [name]: value });

  return (
    <>
      <form className="card filters" onSubmit={search}>
        <label>From<input type="date" value={draft.date_from} onChange={(e) => set("date_from", e.target.value)} /></label>
        <label>To<input type="date" value={draft.date_to} onChange={(e) => set("date_to", e.target.value)} /></label>
        <label>Category
          <select value={draft.category_id} onChange={(e) => set("category_id", e.target.value)}>
            <option value="">Any</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </label>
        <label>Paid by
          <select value={draft.paid_by_id} onChange={(e) => set("paid_by_id", e.target.value)}>
            <option value="">Anyone</option>
            {members.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
          </select>
        </label>
        <label>Min ₹<input className="short" value={draft.amount_min} onChange={(e) => set("amount_min", e.target.value)} /></label>
        <label>Max ₹<input className="short" value={draft.amount_max} onChange={(e) => set("amount_max", e.target.value)} /></label>
        <label>Text<input value={draft.q} onChange={(e) => set("q", e.target.value)} /></label>
        <label className="inline">
          <input type="checkbox" checked={draft.include_deleted === "true"} onChange={(e) => set("include_deleted", String(e.target.checked))} />
          Show deleted
        </label>
        <button>Search</button>
      </form>
      {canMoney && <Link className="button" to={`/wallets/${wallet.id}/expenses/new`}>Add expense</Link>}
      <ErrorBox message={error} />
      {data && (
        <>
          <table>
            <thead><tr><th>Date</th><th>Description</th><th>Category</th><th>Paid by</th><th className="num">Amount</th></tr></thead>
            <tbody>
              {data.items.map((e) => (
                <tr key={e.id} className={e.deleted ? "deleted" : ""}>
                  <td>{formatDate(e.expense_date)}</td>
                  <td><Link to={`/wallets/${wallet.id}/expenses/${e.id}`}>{e.description}</Link>{e.deleted && " (deleted)"}</td>
                  <td>{e.category_name}</td>
                  <td>{e.paid_by_name}</td>
                  <td className="num"><Money paise={e.amount_paise} /></td>
                </tr>
              ))}
            </tbody>
          </table>
          {data.items.length === 0 && <p className="muted">No expenses match.</p>}
          <Pager page={page} total={data.total} pageSize={data.page_size}
                 onPage={(p) => setParams({ ...Object.fromEntries(params), page: String(p) })} />
        </>
      )}
    </>
  );
}
