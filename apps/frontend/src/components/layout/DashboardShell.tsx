import { ReactNode } from "react";
import { Link, NavLink } from "react-router-dom";

import { useAuth } from "../../auth/AuthContext";
import { DashboardRole } from "../../types/dashboard";
import { StatusBadge } from "../ui/StatusBadge";

interface DashboardShellProps {
  role: DashboardRole;
  title: string;
  children: ReactNode;
}

const roleLabels: Record<DashboardRole, string> = {
  voter: "Voter Workspace",
  admin: "Admin Control Center",
  auditor: "Auditor Integrity Desk",
};

const roleNav: Record<DashboardRole, Array<{ to: string; label: string }>> = {
  voter: [
    { to: "/dashboard/voter", label: "Voter Dashboard" },
    { to: "/dashboard/voter/cast-vote", label: "Cast Vote" },
    { to: "/dashboard/voter/verify-receipt", label: "Verify Receipt" },
  ],
  admin: [{ to: "/dashboard/admin", label: "Admin Dashboard" }],
  auditor: [{ to: "/dashboard/auditor", label: "Auditor Dashboard" }],
};

export const DashboardShell = ({ role, title, children }: DashboardShellProps) => (
  <DashboardShellContent role={role} title={title}>
    {children}
  </DashboardShellContent>
);

const DashboardShellContent = ({ role, title, children }: DashboardShellProps) => {
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen bg-paper">
      <div className="mx-auto grid max-w-7xl grid-cols-1 gap-6 px-4 py-6 lg:grid-cols-[260px_1fr]">
        <aside className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
          <h1 className="mb-2 font-heading text-2xl text-ink">ChainVote</h1>
          <p className="mb-4 text-sm text-slate-600">{roleLabels[role]}</p>
          <StatusBadge label="Phase 5 Operational" tone="good" />
          <div className="mt-4 rounded-xl bg-paper p-3 text-sm text-slate-600">
            <p className="font-semibold text-ink">{user?.full_name}</p>
            <p>{user?.email}</p>
          </div>
          <nav className="mt-6 space-y-3 text-sm text-slate-700">
            {roleNav[role].map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `block rounded-lg px-3 py-2 ${isActive ? "bg-tealTrust/10 text-ink" : "hover:bg-slate-100"}`
                }
              >
                {item.label}
              </NavLink>
            ))}
            <Link className="block rounded-lg px-3 py-2 hover:bg-slate-100" to="/">
              Back to Home
            </Link>
            <button onClick={logout} className="block w-full rounded-lg px-3 py-2 text-left hover:bg-slate-100">
              Logout
            </button>
          </nav>
        </aside>

        <main className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft">
          <header className="mb-6 flex items-center justify-between border-b border-slate-100 pb-4">
            <h2 className="font-heading text-2xl text-ink">{title}</h2>
            <StatusBadge label="Demo Ready" tone="good" />
          </header>
          {children}
        </main>
      </div>
    </div>
  );
};
