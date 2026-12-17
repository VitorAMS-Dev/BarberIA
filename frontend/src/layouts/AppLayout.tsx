import { useState } from "react";
import { NavLink, Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";

const links = [["/", "Dashboard"], ["/agendamentos", "Agendamentos"], ["/clientes", "Clientes"],
  ["/profissionais", "Profissionais"], ["/servicos", "Serviços"], ["/configuracoes", "Configurações"]];

export default function AppLayout() {
  const { user, loading, logout } = useAuth();
  const [open, setOpen] = useState(false);
  if (loading) return <p className="p-8 text-slate-400">Carregando...</p>;
  if (!user) return <Navigate to="/login" replace />;

  return (
    <div className="flex min-h-screen">
      <aside className={`${open ? "block" : "hidden"} fixed inset-y-0 z-20 w-60 border-r border-slate-800 bg-slate-900 p-4 md:static md:block`}>
        <h1 className="mb-6 text-xl font-bold text-amber-400">BarberIA</h1>
        <nav className="space-y-1">
          {links.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === "/"} onClick={() => setOpen(false)}
              className={({ isActive }) => `block rounded-lg px-3 py-2 text-sm ${isActive ? "bg-amber-500/15 text-amber-300" : "text-slate-300 hover:bg-slate-800"}`}>
              {label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-slate-800 px-4 py-3">
          <button className="rounded border border-slate-700 px-2 py-1 text-sm md:hidden" onClick={() => setOpen(!open)}>Menu</button>
          <span className="ml-auto mr-4 text-sm text-slate-400">{user.name}</span>
          <button onClick={logout} className="rounded-lg border border-slate-700 px-3 py-1.5 text-sm hover:bg-slate-800">Sair</button>
        </header>
        <main className="flex-1 p-4 md:p-8"><Outlet /></main>
      </div>
    </div>
  );
}
