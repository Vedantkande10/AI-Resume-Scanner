import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import { errorMessage } from "../api";
import { ErrorBox } from "../components/ui";

export default function Login({ mode = "login" }) {
  const isRegister = mode === "register";
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const set = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }));

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    if (!/^\S+@\S+\.\S+$/.test(form.email)) return setError("Enter a valid email address.");
    if (form.password.length < 8) return setError("Password must be at least 8 characters.");
    if (isRegister && form.name.trim().length < 2) return setError("Enter your full name (at least 2 characters).");

    setLoading(true);
    try {
      if (isRegister) await register(form.name.trim(), form.email.trim(), form.password);
      else await login(form.email.trim(), form.password);
      navigate("/");
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-blue-50 via-white to-purple-50 p-4">
      <div className="card w-full max-w-md shadow-lg">
        <h1 className="text-2xl font-semibold">{isRegister ? "Create your account" : "Welcome back"}</h1>
        <p className="mt-1 text-sm text-slate-500">
          {isRegister ? "Start scanning resumes in minutes." : "Sign in to your AI Resume Scanner."}
        </p>

        <form onSubmit={submit} className="mt-6 space-y-4">
          {isRegister && (
            <div>
              <label className="label">Full name</label>
              <input className="input" value={form.name} onChange={set("name")} autoComplete="name" />
            </div>
          )}
          <div>
            <label className="label">Email</label>
            <input className="input" type="email" value={form.email} onChange={set("email")} autoComplete="email" />
          </div>
          <div>
            <label className="label">Password</label>
            <input
              className="input"
              type="password"
              value={form.password}
              onChange={set("password")}
              autoComplete={isRegister ? "new-password" : "current-password"}
            />
          </div>
          <ErrorBox message={error} />
          <button className="btn-primary w-full" type="submit" disabled={loading}>
            {loading ? "Please wait…" : isRegister ? "Create account" : "Sign in"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-slate-500">
          {isRegister ? (
            <>
              Already have an account?{" "}
              <Link className="font-medium text-blue-600" to="/login">Sign in</Link>
            </>
          ) : (
            <>
              New here?{" "}
              <Link className="font-medium text-blue-600" to="/register">Create an account</Link>
            </>
          )}
        </p>
        <p className="mt-4 rounded-lg bg-slate-50 p-3 text-xs text-slate-500">
          Passwords are hashed on the server. Your session expires automatically.
        </p>
      </div>
    </div>
  );
}
