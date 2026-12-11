import DashboardShell from "../../components/DashboardShell";
import { useAuth } from "../../context/AuthContext";

export default function ReceptionDashboard() {
  const { user } = useAuth();
  return (
    <DashboardShell
      title={`Front desk — ${user?.full_name}`}
      subtitle="Registrations, check-ins, queue and billing."
      widgets={[
        { title: "Waiting now", description: "Patients in queue", phase: 3 },
        { title: "Checked in today", description: "Arrivals so far", phase: 3 },
        { title: "Appointments today", description: "Scheduled visits", phase: 2 },
        { title: "Collected today", description: "Payments received at desk", phase: 3 },
      ]}
    />
  );
}
