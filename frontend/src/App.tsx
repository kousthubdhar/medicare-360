import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import { ProtectedRoute, Spinner } from "./components/ProtectedRoute";
import DashboardLayout from "./layouts/DashboardLayout";
import { ROLE_BASE } from "./config/navigation";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import ComingSoon from "./pages/ComingSoon";
import UsersPage from "./pages/owner/UsersPage";
import PatientDashboard from "./pages/dashboards/PatientDashboard";
import DoctorDashboard from "./pages/dashboards/DoctorDashboard";
import OwnerDashboard from "./pages/dashboards/OwnerDashboard";
import ReceptionDashboard from "./pages/dashboards/ReceptionDashboard";
import PharmacyDashboard from "./pages/dashboards/PharmacyDashboard";
import LabDashboard from "./pages/dashboards/LabDashboard";
import type { Role } from "./types";

function Home() {
  const { user, loading } = useAuth();
  if (loading) return <Spinner />;
  return <Navigate to={user ? ROLE_BASE[user.role] : "/login"} replace />;
}

/** One area per role, each with its own dashboard and navigation. */
function roleArea(role: Role, Dashboard: () => JSX.Element, extra?: JSX.Element) {
  return (
    <Route
      key={role}
      path={`${ROLE_BASE[role]}/*`}
      element={<ProtectedRoute allow={[role]}><DashboardLayout /></ProtectedRoute>}
    >
      <Route index element={<Dashboard />} />
      {extra}
      <Route path="*" element={<ComingSoon />} />
    </Route>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      {roleArea("patient", PatientDashboard)}
      {roleArea("doctor", DoctorDashboard)}
      {roleArea("owner", OwnerDashboard, <Route path="users" element={<UsersPage />} />)}
      {roleArea("receptionist", ReceptionDashboard)}
      {roleArea("pharmacist", PharmacyDashboard)}
      {roleArea("lab_staff", LabDashboard)}
      <Route path="*" element={<Home />} />
    </Routes>
  );
}
