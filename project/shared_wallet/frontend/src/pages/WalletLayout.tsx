import { createContext, useContext, useState } from "react";
import { NavLink, Outlet, useParams } from "react-router-dom";

import { api } from "../api/endpoints";
import type { Category, LiveMessage, Member, Wallet } from "../api/types";
import { ErrorBox } from "../components/Feedback";
import { useAuth } from "../auth/AuthContext";
import { useLoad } from "../hooks/useLoad";
import { useSocket } from "../hooks/useSocket";
import { canHandleMoney, isOwner } from "../lib/roles";

interface WalletState {
  wallet: Wallet;
  members: Member[];
  categories: Category[];
  // goes up on every live message, so each tab reloads its own data
  version: number;
  lastMessage: LiveMessage | null;
  canMoney: boolean;
  owner: boolean;
  me: number;
  reloadAll: () => void;
}

const WalletContext = createContext<WalletState | null>(null);

// the tabs of one wallet (doc 1 section 4, screens 4 to 12)
const TABS = [
  ["", "Dashboard"], ["expenses", "Expenses"], ["balances", "Balances"], ["budgets", "Budgets & report"],
  ["recurring", "Recurring"], ["import", "Import"], ["members", "Members"], ["activity", "Activity"],
];

// loads one wallet, keeps it live over a websocket, and draws its tabs around the chosen tab (react doc 04 section 3)
export function WalletLayout() {
  // the :walletId part of the url (react doc 04 section 4)
  const walletId = Number(useParams().walletId);
  const { user } = useAuth();
  const [version, setVersion] = useState(0);
  // only bumped when the wallet itself, its people or its categories change
  const [metaVersion, setMetaVersion] = useState(0);
  const [lastMessage, setLastMessage] = useState<LiveMessage | null>(null);
  const [alert, setAlert] = useState<string | null>(null);

  const wallet = useLoad(() => api.wallet(walletId), [walletId, metaVersion]);
  const members = useLoad(() => api.members(walletId), [walletId, metaVersion]);
  const categories = useLoad(() => api.categories(walletId), [walletId, metaVersion]);

  // every message from /ws/wallets/{id} bumps the version; a budget alert also shows a banner (doc 1 section 11)
  // the socket opens only once the wallet has loaded; a stranger gets 404 and no socket at all
  useSocket(wallet.data ? `/ws/wallets/${walletId}` : null, (message) => {
    setLastMessage(message);
    if (message.type === "import_progress") return;
    if (message.type === "budget_alert") {
      setAlert(`${message.category} is at ${message.percent}% of this month's budget`);
    }
    if (["members_changed", "categories_changed", "wallet_updated", "reconnected"].includes(message.type)) {
      setMetaVersion((v) => v + 1);
    }
    setVersion((v) => v + 1);
  });

  if (wallet.error) return <ErrorBox message={wallet.error} />;
  if (!wallet.data || !members.data || !categories.data || !user) return <p>Loading…</p>;

  const role = wallet.data.my_role;
  const state: WalletState = {
    wallet: wallet.data, members: members.data, categories: categories.data, version, lastMessage,
    canMoney: canHandleMoney(role) && !wallet.data.archived, owner: isOwner(role), me: user.id,
    reloadAll: () => {
      setMetaVersion((v) => v + 1);
      setVersion((v) => v + 1);
    },
  };

  return (
    <WalletContext.Provider value={state}>
      <div className="wallet-head">
        <h1>{wallet.data.name}</h1>
        <span className={`role ${role}`}>{role}</span>
      </div>
      {wallet.data.archived && <p className="notice">This wallet is archived: you can look at everything, but nothing can change.</p>}
      {alert && (
        <p className="alert">
          {alert} <button className="link" onClick={() => setAlert(null)}>Dismiss</button>
        </p>
      )}
      <nav className="tabs">
        {TABS.map(([path, label]) => (
          // NavLink adds class "active" to the tab of the page you're on (react doc 04 section 5)
          <NavLink key={path} to={`/wallets/${walletId}/${path}`} end={path === ""}>{label}</NavLink>
        ))}
      </nav>
      <Outlet />
    </WalletContext.Provider>
  );
}

// how every tab reads the wallet, its people and categories (react doc 05 section 4)
export function useWallet(): WalletState {
  const state = useContext(WalletContext);
  if (state === null) throw new Error("useWallet must be used inside <WalletLayout>");
  return state;
}
