import type { Member, ShareIn, SplitType } from "../api/types";
import { basisPointsToInput, formatRupees, paiseToInput, percentToBasisPoints, rupeesToPaise } from "../lib/money";

// one row per person while editing a split: ticked or not, and the text typed for exact or percent
export interface SplitRow {
  user_id: number;
  name: string;
  included: boolean;
  text: string;
}

// builds the starting rows: everyone ticked for a new expense, or the saved split when editing
export function startRows(people: Member[], splitType: SplitType, saved?: ShareIn[]): SplitRow[] {
  return people.map((p) => {
    const share = saved?.find((s) => s.user_id === p.user_id);
    const text = !share || splitType === "equal" ? "" : splitType === "exact" ? paiseToInput(share.value) : basisPointsToInput(share.value);
    return { user_id: p.user_id, name: p.display_name, included: saved ? share !== undefined : true, text };
  });
}

// the rows -> what the api wants, or an error message to show before sending
export function rowsToShares(rows: SplitRow[], splitType: SplitType): { shares?: ShareIn[]; error?: string } {
  const chosen = rows.filter((r) => r.included);
  if (chosen.length === 0) return { error: "Split between at least one person" };
  const shares: ShareIn[] = [];
  for (const row of chosen) {
    if (splitType === "equal") {
      shares.push({ user_id: row.user_id, value: 0 });
      continue;
    }
    const value = splitType === "exact" ? rupeesToPaise(row.text) : percentToBasisPoints(row.text);
    if (value === null || value <= 0) return { error: `Enter a ${splitType === "exact" ? "positive amount" : "percentage"} for ${row.name}` };
    shares.push({ user_id: row.user_id, value });
  }
  return { shares };
}

interface Props {
  rows: SplitRow[];
  splitType: SplitType;
  amountPaise: number | null;
  disabled?: boolean;
  onRows: (rows: SplitRow[]) => void;
  onSplitType: (splitType: SplitType) => void;
}

// the "how to split, and between whom" part of the expense and recurring-bill forms (doc 1 section 8)
export function SplitEditor({ rows, splitType, amountPaise, disabled, onRows, onSplitType }: Props) {
  // the parent owns the rows; this component only reports changes upward (react doc 02 section 4)
  const update = (userId: number, change: Partial<SplitRow>) =>
    onRows(rows.map((r) => (r.user_id === userId ? { ...r, ...change } : r)));

  // a running total worked out during render, never stored in state (react doc 02 section 5)
  const chosen = rows.filter((r) => r.included);
  const typed = chosen.reduce((sum, r) => sum + ((splitType === "exact" ? rupeesToPaise(r.text) : percentToBasisPoints(r.text)) ?? 0), 0);
  const hint =
    splitType === "equal"
      ? amountPaise && chosen.length ? `About ${formatRupees(Math.floor(amountPaise / chosen.length))} each` : ""
      : splitType === "exact"
        ? `Adds up to ${formatRupees(typed)}${amountPaise ? ` of ${formatRupees(amountPaise)}` : ""}`
        : `Adds up to ${basisPointsToInput(typed)}% of 100%`;

  return (
    <fieldset className="split" disabled={disabled}>
      <legend>Split</legend>
      <div className="row">
        {(["equal", "exact", "percent"] as SplitType[]).map((type) => (
          <label key={type} className="inline">
            <input type="radio" name="split" checked={splitType === type} onChange={() => onSplitType(type)} />
            {type === "equal" ? "Equally" : type === "exact" ? "Exact amounts" : "Percentages"}
          </label>
        ))}
      </div>
      {/* one line per person; key tells react which line is which between renders (react doc 01 section 5) */}
      {rows.map((row) => (
        <div className="row" key={row.user_id}>
          <label className="inline grow">
            <input type="checkbox" checked={row.included} onChange={(e) => update(row.user_id, { included: e.target.checked })} />
            {row.name}
          </label>
          {splitType !== "equal" && row.included && (
            <input className="short" inputMode="decimal" placeholder={splitType === "exact" ? "₹" : "%"} value={row.text}
                   onChange={(e) => update(row.user_id, { text: e.target.value })} />
          )}
        </div>
      ))}
      <p className="muted">{hint}</p>
    </fieldset>
  );
}
