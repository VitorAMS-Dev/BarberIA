import { useEffect, useState } from "react";
import { api } from "../services/api";
import type { Tenant, User } from "../types";

export default function Settings() {
  const [tenant, setTenant] = useState<Tenant | null>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    Promise.all([api<Tenant[]>("/api/v1/tenants"), api<User[]>("/api/v1/users")])
      .then(([t, u]) => { setTenant(t[0] ?? null); setUsers(u); })
      .catch((e) => setError(e instanceof Error ? e.message : "Erro ao carregar."));
  }, []);
  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-semibold">Configurações</h2>
      {error && <p role="alert" className="text-red-400">{error}</p>}
      {tenant && <section className="rounded-xl border border-slate-800 bg-slate-900 p-4">
        <h3 className="mb-2 font-medium">Estabelecimento (dados reais da API)</h3>
        <p className="text-sm text-slate-300">{tenant.name} · {tenant.slug} · {tenant.email}</p></section>}
      <section className="rounded-xl border border-slate-800 bg-slate-900 p-4">
        <h3 className="mb-2 font-medium">Usuários (dados reais da API)</h3>
        <ul className="space-y-1 text-sm text-slate-300">{users.map((u) => <li key={u.id}>{u.name} · {u.email} · {u.role}</li>)}</ul></section>
    </div>
  );
}
