import { Link } from "react-router-dom";

import { api } from "../api/endpoints";
import { BalanceText, BudgetBar, ErrorBox, Money } from "../components/Feedback";
import { useLoad } from "../hooks/useLoad";
import { formatDate } from "../lib/dates";
import { useWallet } from "./WalletLayout";

// screen 4: the wallet dashboard (doc 1 section 4)
export function DashboardPage() {
  const { wallet, version, canMoney } = useWallet();
  // version is in the deps, so any live change in the wallet reloads the dashboard
  const { data, error } = useLoad(() => api.dashboard(wallet.id), [wallet.id, version]);
  if (error) return <ErrorBox message={error} />;
  if (!data) return <p>Loading…</p>;

  const warnings = data.budgets.filter((b) => b.percent >= 80);
  return (
    <>
      <section className="card">
        <h2>Your balance</h2>
        <p className="big"><BalanceText paise={data.my_balance_paise} /></p>
        {canMoney && <Link className="button" to={`/wallets/${wallet.id}/expenses/new`}>Add expense</Link>}
      </section>
      {warnings.map((b) => (
        <p key={b.category_id} className={b.percent >= 100 ? "alert" : "notice"}>
          {b.category_name} has used {b.percent}% of its budget this month
        </p>
      ))}
      <section className="card">
        <h2>Budgets for {data.month}</h2>
        {data.budgets.length === 0 && <p className="muted">No budgets set.</p>}
        {data.budgets.map((b) => (
          <div key={b.category_id} className="budget">
            <div className="row"><span className="grow">{b.category_name}</span><Money paise={b.spent_paise} /> of <Money paise={b.limit_paise} /></div>
            <BudgetBar percent={b.percent} />
          </div>
        ))}
      </section>
      <section className="card">
        <h2>Latest expenses</h2>
        {data.latest_expenses.length === 0 && <p className="muted">Nothing yet.</p>}
        <table>
          <tbody>
            {data.latest_expenses.map((e) => (
              <tr key={e.id}>
                <td>{formatDate(e.expense_date)}</td>
                <td><Link to={`/wallets/${wallet.id}/expenses/${e.id}`}>{e.description}</Link></td>
                <td>{e.paid_by_name}</td>
                <td className="num"><Money paise={e.amount_paise} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );
}
