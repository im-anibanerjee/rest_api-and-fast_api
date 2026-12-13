import { useEffect, useState, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { ApiError } from "../api/client";
import { api } from "../api/endpoints";
import type { Expense, SplitType } from "../api/types";
import { ErrorBox } from "../components/Feedback";
import { SplitEditor, rowsToShares, startRows, type SplitRow } from "../components/SplitEditor";
import { todayText } from "../lib/dates";
import { paiseToInput, rupeesToPaise } from "../lib/money";
import { useWallet } from "./WalletLayout";

// screen 6: add a new expense, or open one to edit or delete it (doc 1 section 8)
export function ExpenseFormPage() {
  const { wallet, members, categories, canMoney, owner, me } = useWallet();
  // "new" for the add form, otherwise the expense's id (react doc 04 section 4)
  const { expenseId } = useParams();
  const isNew = expenseId === undefined;
  const navigate = useNavigate();
  // only owners and members can pay or be in a split
  const people = members.filter((m) => m.role !== "viewer");

  const [expense, setExpense] = useState<Expense | null>(null);
  const [amount, setAmount] = useState("");
  const [description, setDescription] = useState("");
  const [date, setDate] = useState(todayText());
  const [categoryId, setCategoryId] = useState<number>(categories.find((c) => !c.hidden)?.id ?? 0);
  const [paidBy, setPaidBy] = useState<number>(me);
  const [splitType, setSplitType] = useState<SplitType>("equal");
  const [rows, setRows] = useState<SplitRow[]>(() => startRows(people, "equal"));
  const [error, setError] = useState<string | null>(null);
  const [conflict, setConflict] = useState(false);

  // when editing: load the expense and copy it into the form's state (react doc 03 section 4)
  useEffect(() => {
    if (isNew) return;
    api.expense(wallet.id, Number(expenseId)).then((e) => {
      setExpense(e);
      setAmount(paiseToInput(e.amount_paise));
      setDescription(e.description);
      setDate(e.expense_date);
      setCategoryId(e.category_id);
      setPaidBy(e.paid_by_id);
      setSplitType(e.split_type);
      setRows(startRows(people, e.split_type, e.shares));
      setConflict(false);
    }).catch((err: Error) => setError(err.message));
    // not reloaded on live changes, so nobody's typing is wiped; a clash is caught by the version check instead
  }, [wallet.id, expenseId, isNew]);

  // members change only their own expenses; the owner changes anything (doc 1 section 3)
  const editable = canMoney && (isNew || (!!expense && !expense.deleted && (owner || expense.created_by_id === me)));
  const amountPaise = rupeesToPaise(amount);

  const save = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    if (amountPaise === null || amountPaise <= 0) return setError("Enter an amount like 900 or 900.50");
    const { shares, error: splitError } = rowsToShares(rows, splitType);
    if (!shares) return setError(splitError ?? "Check the split");
    const body = { description, amount_paise: amountPaise, expense_date: date, category_id: categoryId, paid_by_id: paidBy, split_type: splitType, shares };
    try {
      if (isNew) await api.addExpense(wallet.id, body);
      else await api.editExpense(wallet.id, Number(expenseId), { ...body, version: expense!.version });
      navigate(`/wallets/${wallet.id}/expenses`);
    } catch (err) {
      // 409: someone else saved first; offer to reload their version (doc 1 section 17)
      if (err instanceof ApiError && err.status === 409) setConflict(true);
      setError((err as Error).message);
    }
  };

  const remove = async () => {
    if (!window.confirm("Delete this expense? It stays in the activity history.")) return;
    try {
      await api.deleteExpense(wallet.id, Number(expenseId));
      navigate(`/wallets/${wallet.id}/expenses`);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  // when editing, show nothing until the expense arrives, so typing can't be overwritten by the load
  if (!isNew && !expense) return error ? <ErrorBox message={error} /> : <p>Loading…</p>;

  // a hidden category can't be picked, except the one an old expense already has
  const choices = categories.filter((c) => !c.hidden || c.id === expense?.category_id);

  return (
    <form className="card" onSubmit={save}>
      <h2>{isNew ? "Add expense" : expense?.deleted ? "Deleted expense" : editable ? "Edit expense" : "Expense"}</h2>
      {expense?.recurring_bill_id && <p className="muted">Added automatically by a recurring bill.</p>}
      {expense?.import_id && <p className="muted">Added by a statement import.</p>}
      <fieldset disabled={!editable}>
        <label>Amount (₹)<input inputMode="decimal" value={amount} onChange={(e) => setAmount(e.target.value)} placeholder="900.50" required /></label>
        <label>Description<input value={description} onChange={(e) => setDescription(e.target.value)} maxLength={100} required /></label>
        <label>Date<input type="date" value={date} max={todayText()} onChange={(e) => setDate(e.target.value)} required /></label>
        <label>Category
          <select value={categoryId} onChange={(e) => setCategoryId(Number(e.target.value))}>
            {choices.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </label>
        <label>Paid by
          <select value={paidBy} onChange={(e) => setPaidBy(Number(e.target.value))}>
            {people.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
          </select>
        </label>
      </fieldset>
      <SplitEditor rows={rows} splitType={splitType} amountPaise={amountPaise} disabled={!editable} onRows={setRows}
                   onSplitType={(type) => { setSplitType(type); setRows(rows.map((r) => ({ ...r, text: "" }))); }} />
      <ErrorBox message={error} />
      {conflict && <button type="button" className="secondary" onClick={() => navigate(0)}>Reload the latest version</button>}
      <div className="row">
        {editable && <button>{isNew ? "Add expense" : "Save changes"}</button>}
        {editable && !isNew && <button type="button" className="danger" onClick={remove}>Delete</button>}
        <button type="button" className="secondary" onClick={() => navigate(-1)}>Back</button>
      </div>
      {!isNew && !editable && !expense?.deleted && (
        <p className="muted">{canMoney ? "Only the person who added this, or the owner, can change it." : "You can look but not change anything here."}</p>
      )}
    </form>
  );
}
