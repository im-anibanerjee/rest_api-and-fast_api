import { useState, type FormEvent } from "react";

import { api } from "../api/endpoints";
import type { RecurringBill, SplitType } from "../api/types";
import { ErrorBox, Money } from "../components/Feedback";
import { SplitEditor, rowsToShares, startRows, type SplitRow } from "../components/SplitEditor";
import { useLoad } from "../hooks/useLoad";
import { WEEKDAYS, formatDate, todayText } from "../lib/dates";
import { paiseToInput, rupeesToPaise } from "../lib/money";
import { useWallet } from "./WalletLayout";

// screen 9: bills the app adds by itself, like rent (doc 1 section 12)
export function RecurringPage() {
  const { wallet, version, owner } = useWallet();
  const bills = useLoad(() => api.recurring(wallet.id), [wallet.id, version]);
  // the bill being edited, "new" for the add form, or null when the form is closed
  const [editing, setEditing] = useState<RecurringBill | "new" | null>(null);
  const [error, setError] = useState<string | null>(null);
  const editable = owner && !wallet.archived;

  const setStatus = async (bill: RecurringBill, status: RecurringBill["status"]) => {
    if (status === "stopped" && !window.confirm(`Stop "${bill.description}" for good?`)) return;
    try {
      await api.setRecurringStatus(wallet.id, bill.id, status);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const schedule = (b: RecurringBill) => (b.frequency === "monthly" ? `Monthly on day ${b.day}` : `Weekly on ${WEEKDAYS[b.day]}`);

  return (
    <>
      <ErrorBox message={bills.error ?? error} />
      {editable && editing === null && <button onClick={() => setEditing("new")}>Add a recurring bill</button>}
      {editing !== null && <BillForm bill={editing === "new" ? null : editing} onDone={() => setEditing(null)} />}
      <table>
        <thead><tr><th>Bill</th><th>Schedule</th><th>Next due</th><th className="num">Amount</th><th>Status</th><th /></tr></thead>
        <tbody>
          {bills.data?.map((b) => (
            <tr key={b.id} className={b.status === "stopped" ? "deleted" : ""}>
              <td>{b.description} <span className="muted">({b.category_name}, paid by {b.paid_by_name})</span></td>
              <td>{schedule(b)}</td>
              <td>{b.status === "stopped" ? "-" : formatDate(b.next_due_date)}</td>
              <td className="num"><Money paise={b.amount_paise} /></td>
              <td>{b.status}</td>
              <td>
                {editable && b.status !== "stopped" && (
                  <>
                    <button className="link" onClick={() => setEditing(b)}>Edit</button>
                    {b.status === "active"
                      ? <button className="link" onClick={() => setStatus(b, "paused")}>Pause</button>
                      : <button className="link" onClick={() => setStatus(b, "active")}>Resume</button>}
                    <button className="link" onClick={() => setStatus(b, "stopped")}>Stop</button>
                  </>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {bills.data?.length === 0 && <p className="muted">No recurring bills.</p>}
    </>
  );
}

// the add / edit form, a separate component with its own state (react doc 01 section 3)
function BillForm({ bill, onDone }: { bill: RecurringBill | null; onDone: () => void }) {
  const { wallet, members, categories, me } = useWallet();
  const people = members.filter((m) => m.role !== "viewer");
  const [description, setDescription] = useState(bill?.description ?? "");
  const [amount, setAmount] = useState(bill ? paiseToInput(bill.amount_paise) : "");
  const [categoryId, setCategoryId] = useState(bill?.category_id ?? categories.find((c) => !c.hidden)?.id ?? 0);
  const [paidBy, setPaidBy] = useState(bill?.paid_by_id ?? me);
  const [frequency, setFrequency] = useState<"monthly" | "weekly">(bill?.frequency ?? "monthly");
  const [day, setDay] = useState(bill?.day ?? 1);
  const [startDate, setStartDate] = useState(todayText());
  const [splitType, setSplitType] = useState<SplitType>(bill?.split_type ?? "equal");
  const [rows, setRows] = useState<SplitRow[]>(() => startRows(people, bill?.split_type ?? "equal", bill?.shares));
  const [error, setError] = useState<string | null>(null);

  const save = async (event: FormEvent) => {
    event.preventDefault();
    const amountPaise = rupeesToPaise(amount);
    if (amountPaise === null || amountPaise <= 0) return setError("Enter an amount like 15000");
    const { shares, error: splitError } = rowsToShares(rows, splitType);
    if (!shares) return setError(splitError ?? "Check the split");
    const body = { description, amount_paise: amountPaise, category_id: categoryId, paid_by_id: paidBy, split_type: splitType, shares, frequency, day };
    try {
      if (bill) await api.editRecurring(wallet.id, bill.id, body);
      else await api.addRecurring(wallet.id, { ...body, start_date: startDate });
      onDone();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <form className="card" onSubmit={save}>
      <h2>{bill ? "Edit recurring bill" : "New recurring bill"}</h2>
      {bill && <p className="muted">Changes apply from the next due date; expenses already added stay as they are.</p>}
      <label>Description<input value={description} onChange={(e) => setDescription(e.target.value)} maxLength={100} required /></label>
      <label>Amount (₹)<input inputMode="decimal" value={amount} onChange={(e) => setAmount(e.target.value)} required /></label>
      <label>Category
        <select value={categoryId} onChange={(e) => setCategoryId(Number(e.target.value))}>
          {categories.filter((c) => !c.hidden).map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
      </label>
      <label>Paid by
        <select value={paidBy} onChange={(e) => setPaidBy(Number(e.target.value))}>
          {people.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
        </select>
      </label>
      <div className="row">
        <label>How often
          <select value={frequency} onChange={(e) => { setFrequency(e.target.value as "monthly" | "weekly"); setDay(e.target.value === "monthly" ? 1 : 0); }}>
            <option value="monthly">Monthly</option>
            <option value="weekly">Weekly</option>
          </select>
        </label>
        <label>{frequency === "monthly" ? "Day of the month" : "Day of the week"}
          <select value={day} onChange={(e) => setDay(Number(e.target.value))}>
            {frequency === "monthly"
              ? Array.from({ length: 28 }, (_, i) => <option key={i + 1} value={i + 1}>{i + 1}</option>)
              : WEEKDAYS.map((name, i) => <option key={i} value={i}>{name}</option>)}
          </select>
        </label>
        {!bill && <label>Starting<input type="date" value={startDate} min={todayText()} onChange={(e) => setStartDate(e.target.value)} /></label>}
      </div>
      <SplitEditor rows={rows} splitType={splitType} amountPaise={rupeesToPaise(amount)} onRows={setRows}
                   onSplitType={(type) => { setSplitType(type); setRows(rows.map((r) => ({ ...r, text: "" }))); }} />
      <ErrorBox message={error} />
      <div className="row">
        <button>{bill ? "Save" : "Add bill"}</button>
        <button type="button" className="secondary" onClick={onDone}>Cancel</button>
      </div>
    </form>
  );
}
