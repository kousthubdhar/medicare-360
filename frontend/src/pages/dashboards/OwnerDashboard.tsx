import DashboardShell from "../../components/DashboardShell";
import { useAuth } from "../../context/AuthContext";

export default function OwnerDashboard() {
  const { user } = useAuth();
  return (
    <DashboardShell
      title={`Hospital overview — ${user?.full_name}`}
      subtitle="Business analytics and administration. Clinical details are never shown here."
      widgets={[
        { title: "Patients today", description: "Total / new / returning", phase: 4 },
        { title: "Collections today", description: "Money actually received", phase: 4 },
        { title: "Pending payments", description: "Outstanding invoice balances", phase: 4 },
        { title: "Net operating balance", description: "Collections − refunds − expenses", phase: 4 },
      ]}
    />
  );
}
