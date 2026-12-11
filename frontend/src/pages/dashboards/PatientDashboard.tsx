import DashboardShell from "../../components/DashboardShell";
import { useAuth } from "../../context/AuthContext";

export default function PatientDashboard() {
  const { user } = useAuth();
  return (
    <DashboardShell
      title={`Welcome, ${user?.full_name}`}
      subtitle="Your health, appointments and bills in one place."
      widgets={[
        { title: "Upcoming appointments", description: "Your next visits", phase: 2 },
        { title: "Active prescriptions", description: "Medicines prescribed to you", phase: 2 },
        { title: "Pending bills", description: "Invoices awaiting payment", phase: 3 },
        { title: "Follow-up due", description: "Next checkup reminder", phase: 4 },
      ]}
    />
  );
}
