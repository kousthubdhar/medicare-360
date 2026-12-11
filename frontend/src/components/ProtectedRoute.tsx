import { Navigate, useLocation } from "react-router-dom";
import { ReactNode } from "react";
import { useAuth } from "../context/AuthContext";
import { ROLE_BASE } from "../config/navigation";
import type { Role } from "../types";

export function Spinner() {
  return (
    <div className="flex h-screen items-center justify-center">
      <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-200 border-t-brand-600" />
    </div>
  );
}

/** Only lets `allow` roles in. Wrong role -> sent to their OWN area. Not logged in -> /login.
 *  (This is for UX only. The REAL protection is the backend, which re-checks every request.) */
export function ProtectedRoute({ allow, children }: { allow: Role[]; children: ReactNode }) {
  const { user, loading } = useAuth();
  const location = useLocation();
  if (loading) return <Spinner />;
  if (!user) return <Navigate to="/login" state={{ from: location }} replace />;
  if (!allow.includes(user.role)) return <Navigate to={ROLE_BASE[user.role]} replace />;
  return <>{children}</>;
}
