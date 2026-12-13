import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { ErrorBox } from "../components/Feedback";

// screen 1: log in (doc 1 section 5)
export function LoginPage() {
  // each box's text lives in state; the input shows it and typing changes it (react doc 02 sections 1 and 3)
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();
  // where to go after logging in, and why we're here, sent by whoever redirected us (react doc 04 section 6)
  const state = useLocation().state as { from?: string; expired?: boolean; registered?: boolean } | null;

  // the form's submit event: stop the browser's own page reload, then call the backend (react doc 02 section 2)
  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await login(username, password);
      navigate(state?.from ?? "/", { replace: true });
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-box">
      <h1>Shared Wallet</h1>
      {state?.expired && <p className="notice">Your session ended. Log in again to carry on.</p>}
      {state?.registered && <p className="notice">Account created. Log in with it now.</p>}
      <form onSubmit={submit}>
        <label>Username<input value={username} onChange={(e) => setUsername(e.target.value)} autoFocus required /></label>
        <label>Password<input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required /></label>
        <ErrorBox message={error} />
        <button disabled={busy}>{busy ? "Logging in…" : "Log in"}</button>
      </form>
      <p>No account yet? <Link to="/register">Register</Link></p>
    </div>
  );
}
