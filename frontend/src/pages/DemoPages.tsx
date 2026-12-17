import DataTable from "../components/DataTable";
import DemoBanner from "../components/DemoBanner";

function Page({ title, columns, rows }: { title: string; columns: string[]; rows: string[][] }) {
  return <div><h2 className="mb-4 text-2xl font-semibold">{title}</h2><DemoBanner /><DataTable columns={columns} rows={rows} /></div>;
}
export const Appointments = () => <Page title="Agendamentos" columns={["Horário", "Cliente", "Profissional", "Serviço", "Status"]}
  rows={[["09:00", "Cliente Exemplo 1", "Profissional A", "Corte", "Confirmado"], ["10:00", "Cliente Exemplo 2", "Profissional B", "Barba", "Agendado"]]} />;
export const Customers = () => <Page title="Clientes" columns={["Nome", "Telefone", "E-mail"]}
  rows={[["Cliente Exemplo 1", "5511900000001", "exemplo1@example.com"], ["Cliente Exemplo 2", "5511900000002", "exemplo2@example.com"]]} />;
export const Professionals = () => <Page title="Profissionais" columns={["Nome", "Telefone", "Situação"]}
  rows={[["Profissional A", "5511900000010", "Ativo"], ["Profissional B", "5511900000011", "Ativo"]]} />;
export const Services = () => <Page title="Serviços" columns={["Serviço", "Duração", "Preço"]}
  rows={[["Corte", "30 min", "R$ 45,00"], ["Barba", "20 min", "R$ 35,00"]]} />;
