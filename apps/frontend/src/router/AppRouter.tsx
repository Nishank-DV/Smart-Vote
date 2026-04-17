import { Navigate, Route, BrowserRouter as Router, Routes } from "react-router-dom";

import { AdminDashboardPage } from "../pages/AdminDashboardPage";
import { AuditorDashboardPage } from "../pages/AuditorDashboardPage";
import { CastVotePage } from "../pages/CastVotePage";
import { HomePage } from "../pages/HomePage";
import { LoginPage } from "../pages/LoginPage";
import { NotFoundPage } from "../pages/NotFoundPage";
import { ReceiptVerificationPage } from "../pages/ReceiptVerificationPage";
import { VoterDashboardPage } from "../pages/VoterDashboardPage";
import { ProtectedRoute } from "./ProtectedRoute";

export const AppRouter = () => {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route element={<ProtectedRoute allowedRoles={["voter"]} />}>
          <Route path="/dashboard/voter" element={<VoterDashboardPage />} />
          <Route path="/dashboard/voter/cast-vote" element={<CastVotePage />} />
          <Route path="/dashboard/voter/verify-receipt" element={<ReceiptVerificationPage />} />
        </Route>
        <Route element={<ProtectedRoute allowedRoles={["admin"]} />}>
          <Route path="/dashboard/admin" element={<AdminDashboardPage />} />
        </Route>
        <Route element={<ProtectedRoute allowedRoles={["auditor"]} />}>
          <Route path="/dashboard/auditor" element={<AuditorDashboardPage />} />
        </Route>
        <Route path="/home" element={<Navigate to="/" replace />} />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </Router>
  );
};
