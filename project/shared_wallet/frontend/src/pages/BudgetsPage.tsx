import { useState } from "react";

import { api } from "../api/endpoints";
import { BudgetBar, ErrorBox, Money } from "../components/Feedback";
import { useLoad } from "../hooks/useLoad";
import { monthOf, todayText } from "../lib/dates";
import { paiseToInput, rupeesToPaise } from "../lib/money";
import { useWallet } from "./WalletLayout";

// screen 8: budgets for a month, plus that month's report (doc 1 sections 10 and 16)
export function BudgetsPage() {
  const { wallet, categories, version, owner } = useWallet();
  const [month, setMonth] = useState(monthOf(todayText()));
  const budgets = useLoad(() => api.budgets(wallet.id, month), [wallet.id, month, version]);
  const report = useLoad(() => api.monthlyReport(wallet.id, month), [wallet.id, month, version]);
  // what the owner has typed into each category's limit box, by category id
  const [limits, setLimits] = useState<Record<number, string>>({});
  const [error, setError] = useState<string | null>(null);
  const editable = owner && !wallet.archived;

  const save = async (categoryId: number) => {
    const paise = rupeesToPaise(limits[categoryId] ?? "");
    if (paise === null || paise <= 0) return setError("Enter a monthly limit like 5000");
    setError(null);
    try {
      await api.setBudget(wallet.id, categoryId, paise);
      setLimits({ ...limits, [categoryId]: "" });
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const remove = async (categoryId: number) => {
    try {
      await api.removeBudget(wallet.id, categoryId);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <>
      <label className="inline">Month <input type="month" value={month} onChange={(e) => setMonth(e.target.value)} /></label>
      <ErrorBox message={budgets.error ?? report.error ?? error} />
      <section className="card">
        <h2>Budgets</h2>
        {budgets.data?.items.length === 0 && <p className="muted">No budgets yet.</p>}
        {budgets.data?.items.map((b) => (
          <div key={b.category_id} className="budget">
            <div className="row">
              <span className="grow">{b.category_name}</span>
              <Money paise={b.spent_paise} /> of <Money paise={b.limit_paise} /> ({b.percent}%)
              {editable && <button className="link" onClick={() => remove(b.category_id)}>Remove</button>}
            </div>
            <BudgetBar percent={b.percent} />
          </div>
        ))}
      </section>
      {editable && (
        <section className="card">
          <h2>Set a monthly limit</h2>
          {categories.filter((c) => !c.hidden).map((c) => {
            const current = budgets.data?.items.find((b) => b.category_id === c.id);
            return (
              <div className="row" key={c.id}>
                <span className="grow">{c.name}</span>
                <input className="short" inputMode="decimal" placeholder={current ? paiseToInput(current.limit_paise) : "₹ per month"}
                       value={limits[c.id] ?? ""} onChange={(e) => setLimits({ ...limits, [c.id]: e.target.value })} />
                <button className="secondary" onClick={() => save(c.id)}>{current ? "Change" : "Set"}</button>
              </div>
            );
          })}
        </section>
      )}
      {report.data && (
        <section className="card">
          <h2>Report for {report.data.month}</h2>
          <p><Money paise={report.data.total_paise} /> spent in {report.data.expense_count} expenses</p>
          <h3>By category</h3>
          <table>
            <tbody>
              {report.data.by_category.map((c) => (
                <tr key={c.category_id}>
                  <td>{c.name}</td>
                  <td className="num"><Money paise={c.spent_paise} /></td>
                  <td className="num">{c.limit_paise !== null ? <>of <Money paise={c.limit_paise} /> ({c.percent}%)</> : "no budget"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <h3>By person</h3>
          <table>
            <thead><tr><th>Person</th><th className="num">Paid</th><th className="num">Their share</th><th className="num">Difference</th></tr></thead>
            <tbody>
              {report.data.by_person.map((p) => (
                <tr key={p.user_id}>
                  <td>{p.name}</td>
                  <td className="num"><Money paise={p.paid_paise} /></td>
                  <td className="num"><Money paise={p.share_paise} /></td>
                  <td className="num"><Money paise={p.difference_paise} signed /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
    </>
  );
}
