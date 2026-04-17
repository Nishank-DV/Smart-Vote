import { Navigate, Outlet } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { UserRole } from "../types/api";

interface ProtectedRouteProps {
  allowedRoles?: UserRole[];
}

export const ProtectedRoute = ({ allowedRoles }: ProtectedRouteProps) => {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-paper">
        <p className="text-slate-600">Loading secure session...</p>
      </main>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    const fallback = user.role === "admin" ? "/dashboard/admin" : user.role === "auditor" ? "/dashboard/auditor" : "/dashboard/voter";
    return <Navigate to={fallback} replace />;
  }

  return <Outlet />;
};
