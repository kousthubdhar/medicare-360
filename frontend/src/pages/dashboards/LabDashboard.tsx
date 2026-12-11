import DashboardShell from "../../components/DashboardShell";
import { useAuth } from "../../context/AuthContext";

export default function LabDashboard() {
  const { user } = useAuth();
  return (
    <DashboardShell
      title={`Laboratory — ${user?.full_name}`}
      subtitle="Test requests, samples and reports."
      widgets={[
        { title: "New requests", description: "Awaiting sample collection", phase: 5 },
        { title: "In processing", description: "Samples being tested", phase: 5 },
        { title: "Reports to upload", description: "Results pending entry", phase: 5 },
        { title: "Completed today", description: "Reports delivered", phase: 5 },
      ]}
    />
  );
}
