import { useState } from "react";

import { api } from "../api/endpoints";
import { ErrorBox, Pager } from "../components/Feedback";
import { useLoad } from "../hooks/useLoad";
import { formatDateTime } from "../lib/dates";
import { useWallet } from "./WalletLayout";

// the kinds of change you can filter by; "expense" matches expense.added, .edited and .deleted
const KINDS = ["expense", "settlement", "budget", "recurring", "import", "member", "invite", "category", "wallet"];

// screen 12: the wallet's permanent history, newest first, 30 per page (doc 1 section 14)
export function ActivityPage() {
  const { wallet, members, version } = useWallet();
  const [actor, setActor] = useState<number | undefined>();
  const [kind, setKind] = useState<string | undefined>();
  const [page, setPage] = useState(1);
  const { data, error } = useLoad(() => api.activity(wallet.id, { actor_id: actor, action: kind }, page), [wallet.id, actor, kind, page, version]);

  return (
    <>
      <div className="row">
        <select value={actor ?? ""} onChange={(e) => { setActor(Number(e.target.value) || undefined); setPage(1); }}>
          <option value="">Everyone</option>
          {members.map((m) => <option key={m.user_id} value={m.user_id}>{m.display_name}</option>)}
        </select>
        <select value={kind ?? ""} onChange={(e) => { setKind(e.target.value || undefined); setPage(1); }}>
          <option value="">Every kind of change</option>
          {KINDS.map((k) => <option key={k} value={k}>{k}</option>)}
        </select>
      </div>
      <ErrorBox message={error} />
      <ul className="timeline">
        {data?.items.map((a) => (
          <li key={a.id}>
            <span className="muted">{formatDateTime(a.created_at)}</span> {a.summary}
            {/* an edit's old and new values: "amount: ₹900.00 → ₹950.00" */}
            {Object.entries(a.changes).map(([field, [before, after]]) => (
              <div key={field} className="change">{field}: {String(before)} → {String(after)}</div>
            ))}
          </li>
        ))}
      </ul>
      {data && <Pager page={page} total={data.total} pageSize={data.page_size} onPage={setPage} />}
    </>
  );
}
