import { Route, Routes } from "react-router-dom";
import AppLayout from "./layouts/AppLayout";
import Dashboard from "./pages/Dashboard";
import { Appointments, Customers, Professionals, Services } from "./pages/DemoPages";
import Login from "./pages/Login";
import Settings from "./pages/Settings";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<AppLayout />}>
        <Route index element={<Dashboard />} />
        <Route path="agendamentos" element={<Appointments />} />
        <Route path="clientes" element={<Customers />} />
        <Route path="profissionais" element={<Professionals />} />
        <Route path="servicos" element={<Services />} />
        <Route path="configuracoes" element={<Settings />} />
      </Route>
    </Routes>
  );
}
