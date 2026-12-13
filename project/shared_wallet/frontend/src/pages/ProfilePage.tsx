import { useState, type FormEvent } from "react";

import { api } from "../api/endpoints";
import { useAuth } from "../auth/AuthContext";
import { ErrorBox } from "../components/Feedback";

// screen 14: profile; change display name or password (doc 1 section 5)
export function ProfilePage() {
  const { user, setUser } = useAuth();
  const [name, setName] = useState(user?.display_name ?? "");
  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // runs an api call, then shows done or the error
  const run = async (event: FormEvent, action: () => Promise<void>, done: string) => {
    event.preventDefault();
    setError(null);
    setMessage(null);
    try {
      await action();
      setMessage(done);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <>
      <h1>Profile</h1>
      <p>Username <b>{user?.username}</b> · {user?.email}</p>
      {message && <p className="notice">{message}</p>}
      <ErrorBox message={error} />
      <form className="card" onSubmit={(e) => run(e, async () => setUser(await api.updateMe(name)), "Display name saved")}>
        <h2>Display name</h2>
        <label>Display name<input value={name} onChange={(e) => setName(e.target.value)} maxLength={50} required /></label>
        <button>Save</button>
      </form>
      <form className="card" onSubmit={(e) => run(e, async () => {
        await api.changePassword(oldPassword, newPassword);
        setOldPassword("");
        setNewPassword("");
      }, "Password changed")}>
        <h2>Password</h2>
        <label>Current password<input type="password" value={oldPassword} onChange={(e) => setOldPassword(e.target.value)} required /></label>
        <label>New password<input type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} minLength={8} required /></label>
        <button>Change password</button>
      </form>
    </>
  );
}
