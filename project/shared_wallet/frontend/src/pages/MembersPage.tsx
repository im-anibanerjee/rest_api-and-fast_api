import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { api } from "../api/endpoints";
import type { Role } from "../api/types";
import { ErrorBox, Money } from "../components/Feedback";
import { useLoad } from "../hooks/useLoad";
import { useWallet } from "./WalletLayout";

// screen 11: people, roles, invites, leaving, and (for the owner) the wallet's settings (doc 1 section 6)
export function MembersPage() {
  const { wallet, categories, version, owner, me, reloadAll } = useWallet();
  // loaded here, not taken from the wallet context, because balances change with every expense
  const members = useLoad(() => api.members(wallet.id), [wallet.id, version]);
  const invites = useLoad(() => api.walletInvites(wallet.id), [wallet.id, version]);
  const [username, setUsername] = useState("");
  const [role, setRole] = useState<Role>("member");
  const [newCategory, setNewCategory] = useState("");
  const [name, setName] = useState(wallet.name);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();
  const editable = owner && !wallet.archived;

  // runs any change, shows its error if it fails, and reloads on success
  const act = async (action: () => Promise<unknown>, confirmText?: string) => {
    if (confirmText && !window.confirm(confirmText)) return;
    setError(null);
    try {
      await action();
      reloadAll();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const invite = (event: FormEvent) => {
    event.preventDefault();
    act(async () => {
      await api.invite(wallet.id, username, role);
      setUsername("");
    });
  };

  const leave = () =>
    act(async () => {
      await api.leave(wallet.id);
      navigate("/");
    }, `Leave ${wallet.name}?`);

  return (
    <>
      <ErrorBox message={members.error ?? error} />
      <table>
        <thead><tr><th>Person</th><th>Role</th><th className="num">Balance</th><th /></tr></thead>
        <tbody>
          {members.data?.map((m) => (
            <tr key={m.user_id}>
              <td>{m.display_name} <span className="muted">@{m.username}</span>{m.user_id === me && " (you)"}</td>
              <td>
                {editable && m.role !== "owner" ? (
                  <select value={m.role} onChange={(e) => act(() => api.changeRole(wallet.id, m.user_id, e.target.value as Role))}>
                    <option value="member">member</option>
                    <option value="viewer">viewer</option>
                  </select>
                ) : <span className={`role ${m.role}`}>{m.role}</span>}
              </td>
              <td className="num"><Money paise={m.balance_paise} signed /></td>
              <td>
                {editable && m.role === "member" && (
                  <button className="link" onClick={() => act(() => api.transferOwnership(wallet.id, m.user_id), `Make ${m.display_name} the owner? You become a member.`)}>
                    Make owner
                  </button>
                )}
                {editable && m.role !== "owner" && (
                  <button className="link" onClick={() => act(() => api.removeMember(wallet.id, m.user_id), `Remove ${m.display_name}?`)}>Remove</button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {!owner && !wallet.archived && <button className="secondary" onClick={leave}>Leave this wallet</button>}

      <section className="card">
        <h2>Pending invites</h2>
        {invites.data?.length === 0 && <p className="muted">None.</p>}
        {invites.data?.map((i) => (
          <div className="row" key={i.id}>
            <span className="grow">@{i.username} as {i.role}, invited by {i.invited_by_name}</span>
            {editable && <button className="link" onClick={() => act(() => api.cancelInvite(wallet.id, i.id))}>Cancel</button>}
          </div>
        ))}
        {editable && (
          <form className="row" onSubmit={invite}>
            <input placeholder="username" value={username} onChange={(e) => setUsername(e.target.value)} required />
            <select value={role} onChange={(e) => setRole(e.target.value as Role)}>
              <option value="member">as member</option>
              <option value="viewer">as viewer</option>
            </select>
            <button>Invite</button>
          </form>
        )}
      </section>

      {owner && (
        <section className="card">
          <h2>Wallet settings</h2>
          {editable && (
            <>
              <form className="row" onSubmit={(e) => { e.preventDefault(); act(() => api.updateWallet(wallet.id, { name })); }}>
                <input value={name} onChange={(e) => setName(e.target.value)} maxLength={50} required />
                <button className="secondary">Rename</button>
              </form>
              <h3>Categories</h3>
              {categories.map((c) => (
                <div className="row" key={c.id}>
                  <span className={`grow ${c.hidden ? "muted" : ""}`}>{c.name}{c.hidden && " (hidden)"}</span>
                  <button className="link" onClick={() => act(() => api.updateCategory(wallet.id, c.id, { hidden: !c.hidden }))}>
                    {c.hidden ? "Unhide" : "Hide"}
                  </button>
                </div>
              ))}
              <form className="row" onSubmit={(e) => { e.preventDefault(); act(async () => { await api.addCategory(wallet.id, newCategory); setNewCategory(""); }); }}>
                <input placeholder="new category" value={newCategory} onChange={(e) => setNewCategory(e.target.value)} maxLength={30} required />
                <button className="secondary">Add category</button>
              </form>
            </>
          )}
          <button className="secondary" onClick={() => act(() => api.archiveWallet(wallet.id, !wallet.archived),
            wallet.archived ? undefined : "Archive this wallet? Nobody can change anything until you reopen it.")}>
            {wallet.archived ? "Reopen wallet" : "Archive wallet"}
          </button>
        </section>
      )}
    </>
  );
}
