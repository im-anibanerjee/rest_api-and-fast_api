import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";

import { api } from "../api/endpoints";
import { useBell } from "../auth/BellContext";
import { BalanceText, ErrorBox } from "../components/Feedback";
import { useLoad } from "../hooks/useLoad";

// screen 3: my wallets, invites waiting for me, and a new-wallet form (doc 1 section 6)
export function WalletsPage() {
  // a new invite arrives as a live notification, which bumps the bell's version and reloads this page
  const { version } = useBell();
  const wallets = useLoad(() => api.myWallets(), [version]);
  const invites = useLoad(() => api.myInvites(), [version]);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const create = async (event: FormEvent) => {
    event.preventDefault();
    try {
      const wallet = await api.createWallet(name, description);
      navigate(`/wallets/${wallet.id}`);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  const answer = async (inviteId: number, accept: boolean) => {
    try {
      await (accept ? api.acceptInvite(inviteId) : api.declineInvite(inviteId));
      invites.reload();
      wallets.reload();
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <>
      <h1>My wallets</h1>
      <ErrorBox message={wallets.error ?? invites.error ?? error} />
      {/* && draws the part on the right only when the left side is true (react doc 01 section 6) */}
      {invites.data && invites.data.length > 0 && (
        <section className="card">
          <h2>Invites waiting for you</h2>
          {invites.data.map((invite) => (
            <div className="row" key={invite.id}>
              <span className="grow">{invite.invited_by_name} invited you to <b>{invite.wallet_name}</b> as {invite.role}</span>
              <button onClick={() => answer(invite.id, true)}>Accept</button>
              <button className="secondary" onClick={() => answer(invite.id, false)}>Decline</button>
            </div>
          ))}
        </section>
      )}
      <div className="cards">
        {/* one card per wallet, drawn from the array with map (react doc 01 section 5) */}
        {wallets.data?.map((wallet) => (
          <Link to={`/wallets/${wallet.id}`} className={`card wallet-card ${wallet.archived ? "archived" : ""}`} key={wallet.id}>
            <h2>{wallet.name}</h2>
            <p className="muted">{wallet.description}</p>
            <p><span className={`role ${wallet.my_role}`}>{wallet.my_role}</span> · {wallet.member_count} people{wallet.archived && " · archived"}</p>
            <p><BalanceText paise={wallet.my_balance_paise} /></p>
          </Link>
        ))}
      </div>
      {wallets.data?.length === 0 && <p className="muted">No wallets yet. Create one below, or ask someone to invite you.</p>}
      <form className="card" onSubmit={create}>
        <h2>New wallet</h2>
        <label>Name<input value={name} onChange={(e) => setName(e.target.value)} maxLength={50} required /></label>
        <label>Description<input value={description} onChange={(e) => setDescription(e.target.value)} maxLength={200} /></label>
        <button>Create wallet</button>
      </form>
    </>
  );
}
