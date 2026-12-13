import { useNavigate } from "react-router-dom";

import { api } from "../api/endpoints";
import type { Notification } from "../api/types";
import { useBell } from "../auth/BellContext";
import { ErrorBox } from "../components/Feedback";
import { useLoad } from "../hooks/useLoad";
import { formatDateTime } from "../lib/dates";

// screen 13: notifications across all wallets (doc 1 section 15)
export function NotificationsPage() {
  const bell = useBell();
  const { data, error, reload } = useLoad(() => api.notifications(), [bell.version]);
  const navigate = useNavigate();

  // clicking one marks it read and opens the screen it links to
  const open = async (n: Notification) => {
    if (!n.read) await api.markRead(n.id);
    bell.refresh();
    if (n.link) navigate(n.link);
    else reload();
  };

  const readAll = async () => {
    await api.markAllRead();
    bell.refresh();
    reload();
  };

  return (
    <>
      <div className="row">
        <h1 className="grow">Notifications</h1>
        <button className="secondary" onClick={readAll} disabled={!data?.unread}>Mark all as read</button>
      </div>
      <ErrorBox message={error} />
      {data?.items.length === 0 && <p className="muted">Nothing yet.</p>}
      <ul className="notifications">
        {data?.items.map((n) => (
          <li key={n.id} className={n.read ? "" : "unread"} onClick={() => open(n)}>
            <span className="muted">{formatDateTime(n.created_at)}</span> {n.message}
          </li>
        ))}
      </ul>
    </>
  );
}
