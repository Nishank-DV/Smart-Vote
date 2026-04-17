import { Link, NavLink } from "react-router-dom";

import { useAuth } from "../../auth/AuthContext";

const navItems = [
  { to: "/", label: "Home" },
];

const roleHome = {
  voter: "/dashboard/voter",
  admin: "/dashboard/admin",
  auditor: "/dashboard/auditor",
};

export const Navbar = () => {
  const { user, logout } = useAuth();

  return (
    <header className="sticky top-0 z-20 border-b border-white/20 bg-slateDeep/85 backdrop-blur-md">
      <nav className="mx-auto flex max-w-6xl items-center justify-between px-5 py-4 text-white">
        <Link to="/" className="font-heading text-xl font-semibold tracking-tight">
          ChainVote
        </Link>
        <ul className="hidden items-center gap-5 text-sm md:flex">
          {navItems.map((item) => (
            <li key={item.to}>
              <NavLink
                to={item.to}
                className={({ isActive }) =>
                  `transition ${isActive ? "text-mintSignal" : "text-slate-100 hover:text-white"}`
                }
              >
                {item.label}
              </NavLink>
            </li>
          ))}
          {!user && (
            <li>
              <NavLink to="/login" className="text-slate-100 transition hover:text-white">
                Login
              </NavLink>
            </li>
          )}
          {user && (
            <>
              <li>
                <NavLink to={roleHome[user.role]} className="text-slate-100 transition hover:text-white">
                  Dashboard
                </NavLink>
              </li>
              {user.role === "voter" && (
                <li>
                  <NavLink to="/dashboard/voter/cast-vote" className="text-slate-100 transition hover:text-white">
                    Cast Vote
                  </NavLink>
                </li>
              )}
              {user.role === "voter" && (
                <li>
                  <NavLink to="/dashboard/voter/verify-receipt" className="text-slate-100 transition hover:text-white">
                    Verify Receipt
                  </NavLink>
                </li>
              )}
              <li>
                <button onClick={logout} className="rounded-lg bg-white/10 px-3 py-1.5 font-semibold hover:bg-white/20">
                  Logout
                </button>
              </li>
            </>
          )}
        </ul>
      </nav>
    </header>
  );
};
