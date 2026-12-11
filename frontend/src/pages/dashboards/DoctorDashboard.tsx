import DashboardShell from "../../components/DashboardShell";
import { useAuth } from "../../context/AuthContext";

export default function DoctorDashboard() {
  const { user } = useAuth();
  return (
    <DashboardShell
      title={`Good day, ${user?.full_name}`}
      subtitle="Your schedule, patients and consultations."
      widgets={[
        { title: "Today's appointments", description: "Patients booked for today", phase: 2 },
        { title: "In waiting room", description: "Checked-in patients", phase: 3 },
        { title: "Pending lab reviews", description: "Reports awaiting your review", phase: 5 },
        { title: "Follow-ups this week", description: "Patients you asked to return", phase: 4 },
      ]}
    />
  );
}
