import { useState, type ChangeEvent, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";

import { api } from "../api/endpoints";
import { ErrorBox } from "../components/Feedback";

// screen 2: register (doc 1 section 5)
export function RegisterPage() {
  // one state object for the whole form instead of four separate ones (react doc 02 section 3)
  const [form, setForm] = useState({ username: "", display_name: "", email: "", password: "" });
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  // returns a change handler for one field; [field] picks which key of the object to replace
  const field = (name: keyof typeof form) => (e: ChangeEvent<HTMLInputElement>) => setForm({ ...form, [name]: e.target.value });

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    try {
      await api.register(form);
      // doc 1's screen map: register leads to log in
      navigate("/login", { state: { registered: true } });
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <div className="auth-box">
      <h1>Create an account</h1>
      <form onSubmit={submit}>
        <label>Username<input value={form.username} onChange={field("username")} pattern="[A-Za-z0-9_]{3,30}"
                              title="3-30 letters, numbers or _" required /></label>
        <label>Display name<input value={form.display_name} onChange={field("display_name")} maxLength={50} required /></label>
        <label>Email<input type="email" value={form.email} onChange={field("email")} required /></label>
        <label>Password<input type="password" value={form.password} onChange={field("password")} minLength={8} required /></label>
        <ErrorBox message={error} />
        <button>Register</button>
      </form>
      <p>Already registered? <Link to="/login">Log in</Link></p>
    </div>
  );
}
