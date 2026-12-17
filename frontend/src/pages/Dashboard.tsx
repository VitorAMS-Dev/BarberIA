import DemoBanner from "../components/DemoBanner";

const cards = [["Agendamentos hoje", "12"], ["Faturamento do mês", "R$ 8.450"], ["Clientes ativos", "184"], ["Taxa de ocupação", "76%"]];
const week = [["Seg", 40], ["Ter", 65], ["Qua", 55], ["Qui", 80], ["Sex", 95], ["Sáb", 100]] as const;

export default function Dashboard() {
  return (
    <div>
      <h2 className="mb-4 text-2xl font-semibold">Dashboard</h2>
      <DemoBanner />
      <div className="mb-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {cards.map(([t, v]) => <div key={t} className="rounded-xl border border-slate-800 bg-slate-900 p-4">
          <p className="text-sm text-slate-400">{t}</p><p className="mt-1 text-2xl font-bold">{v}</p></div>)}
      </div>
      <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
        <p className="mb-3 text-sm text-slate-400">Ocupação da semana (%)</p>
        <div className="flex h-40 items-end gap-3">
          {week.map(([d, h]) => <div key={d} className="flex flex-1 flex-col items-center gap-1">
            <div className="w-full rounded-t bg-amber-500" style={{ height: `${h}%` }} /><span className="text-xs text-slate-400">{d}</span></div>)}
        </div>
      </div>
    </div>
  );
}
