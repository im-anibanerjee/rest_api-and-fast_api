import { useState, type FormEvent } from "react";

import { api } from "../api/endpoints";
import type { Suggestion } from "../api/types";
import { ErrorBox, Money } from "../components/Feedback";
import { useLoad } from "../hooks/useLoad";
import { formatDate, todayText } from "../lib/dates";
import { paiseToInput, rupeesToPaise } from "../lib/money";
import { useWallet } from "./WalletLayout";

// screen 7: balances, who should pay whom, and recorded payments (doc 1 section 9)
export function BalancesPage() {
  const { wallet, members, version, canMoney, owner, me } = useWallet();
  const balances = useLoad(() => api.balances(wallet.id), [wallet.id, version]);
  const payments = useLoad(() => api.settlements(wallet.id), [wallet.id, version]);
  const people = members.filter((m) => m.role !== "viewer");
  const [form, setForm] = useState({ from: me, to: people.find((p) => p.user_id !== me)?.user_id ?? me, amount: "", date: todayText(), note: "" });
  const [error, setError] = useState<string | null>(null);

  // a member may record only payments they're part of; the owner may record any (doc 1 section 3)
  const mayRecord = (from: number, to: number) => canMoney && (owner || from === me || to === me);

  // "Record this payment" copies a suggestion into the form below
  const copySuggestion = (s: Suggestion) => setForm({ ...form, from: s.from_user_id, to: s.to_user_id, amount: paiseToInput(s.amount_paise) });

  const record = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    const amount = rupeesToPaise(form.amount);
    if (amount === null || amount <= 0) return setError("Enter an amount like 1000 or 999.50");
    try {
      await api.recordPayment(wallet.id, { from_user_id: form.from, to_user_id: form.to, amount_paise: amount, settled_on: form.date, note: form.note });
      setForm({ ...form, amount: "", note: "" });
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const remove = async (id: number) => {
    if (!window.confirm("Delete this payment? Balances go back to how they were.")) return;
    try {
      await api.deletePayment(wallet.id, id);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <>
      <ErrorBox message={balances.error ?? payments.error ?? error} />
      <section className="card">
        <h2>Balances</h2>
        <table>
          <tbody>
            {balances.data?.balances.map((b) => (
              <tr key={b.user_id}><td>{b.name}</td><td className="num"><Money paise={b.balance_paise} signed /></td></tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="card">
        <h2>Fewest payments to settle up</h2>
        {balances.data?.suggestions.length === 0 && <p className="muted">Everyone is even.</p>}
        {balances.data?.suggestions.map((s) => (
          <div className="row" key={`${s.from_user_id}-${s.to_user_id}`}>
            <span className="grow">{s.from_name} pays {s.to_name} <Money paise={s.amount_paise} /></span>
            {mayRecord(s.from_user_id, s.to_user_id) && <button className="secondary" onClick={() => copySuggestion(s)}>Record this payment</button>}
          </div>
        ))}
      </section>
      {canMoney && (
        <form className="card" onSubmit={record}>
          <h2>Record a payment</h2>
          <div className="row">
            <label>From
              <select value={form.from} onChange={(e) => setForm({ ...form, from: Number(e.target.value) })}>
                {people.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
              </select>
            </label>
            <label>To
              <select value={form.to} onChange={(e) => setForm({ ...form, to: Number(e.target.value) })}>
                {people.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
              </select>
            </label>
            <label>Amount (₹)<input className="short" inputMode="decimal" value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} required /></label>
            <label>Date<input type="date" value={form.date} max={todayText()} onChange={(e) => setForm({ ...form, date: e.target.value })} /></label>
          </div>
          <label>Note<input value={form.note} maxLength={100} onChange={(e) => setForm({ ...form, note: e.target.value })} placeholder="UPI, cash…" /></label>
          <button disabled={!mayRecord(form.from, form.to)}>Record payment</button>
        </form>
      )}
      <section className="card">
        <h2>Past payments</h2>
        <table>
          <tbody>
            {payments.data?.map((p) => (
              <tr key={p.id} className={p.deleted ? "deleted" : ""}>
                <td>{formatDate(p.settled_on)}</td>
                <td>{p.from_name} paid {p.to_name}{p.note && ` · ${p.note}`}{p.deleted && " (deleted)"}</td>
                <td className="num"><Money paise={p.amount_paise} /></td>
                <td>{!p.deleted && canMoney && (owner || p.created_by_id === me) && <button className="link" onClick={() => remove(p.id)}>Delete</button>}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </>
  );
}
