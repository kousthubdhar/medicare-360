import DashboardShell from "../../components/DashboardShell";
import { useAuth } from "../../context/AuthContext";

export default function PharmacyDashboard() {
  const { user } = useAuth();
  return (
    <DashboardShell
      title={`Pharmacy — ${user?.full_name}`}
      subtitle="Stock, prescriptions and sales."
      widgets={[
        { title: "Low-stock items", description: "Below reorder level", phase: 5 },
        { title: "Expiring soon", description: "Batches expiring in 90 days", phase: 5 },
        { title: "Prescriptions to dispense", description: "Waiting for pharmacy", phase: 5 },
        { title: "Sales today", description: "Pharmacy invoices", phase: 5 },
      ]}
    />
  );
}
