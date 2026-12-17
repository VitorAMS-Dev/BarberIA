import { useState, type FormEvent } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";

export default function Login() {
  const { user, login } = useAuth();
  const nav = useNavigate();
  const [f, setF] = useState({ slug: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  if (user) return <Navigate to="/" replace />;

  const submit = async (e: FormEvent) => {
    e.preventDefault(); setError(""); setBusy(true);
    try { await login(f.slug.trim(), f.email.trim(), f.password); nav("/"); }
    catch (err) { setError(err instanceof Error ? err.message : "Falha no login."); }
    finally { setBusy(false); }
  };
  const input = "w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm outline-none focus:border-amber-400";
  return (
    <div className="grid min-h-screen place-items-center p-4">
      <form onSubmit={submit} className="w-full max-w-sm space-y-4 rounded-2xl border border-slate-800 bg-slate-900 p-6">
        <h1 className="text-2xl font-bold text-amber-400">BarberIA</h1>
        <label className="block text-sm">Estabelecimento (slug)
          <input required className={input} value={f.slug} onChange={(e) => setF({ ...f, slug: e.target.value })} placeholder="barbearia-central" /></label>
        <label className="block text-sm">E-mail
          <input required type="email" className={input} value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })} /></label>
        <label className="block text-sm">Senha
          <input required type="password" className={input} value={f.password} onChange={(e) => setF({ ...f, password: e.target.value })} /></label>
        {error && <p role="alert" className="text-sm text-red-400">{error}</p>}
        <button disabled={busy} className="w-full rounded-lg bg-amber-500 py-2 font-medium text-slate-950 hover:bg-amber-400 disabled:opacity-60">
          {busy ? "Entrando..." : "Entrar"}</button>
      </form>
    </div>
  );
}
