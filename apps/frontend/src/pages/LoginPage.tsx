import { FormEvent, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { Footer } from "../components/layout/Footer";
import { Navbar } from "../components/layout/Navbar";
import { API_BASE_URL, apiRequest, ApiError } from "../lib/api";
import { HealthResponse } from "../types/api";

const resolveDashboardRoute = (role: string): string => {
  if (role === "admin") return "/dashboard/admin";
  if (role === "auditor") return "/dashboard/auditor";
  return "/dashboard/voter";
};

export const LoginPage = () => {
  const navigate = useNavigate();
  const { user, login } = useAuth();

  const [email, setEmail] = useState("admin@chainvote.local");
  const [password, setPassword] = useState("Password@123");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [backendStatus, setBackendStatus] = useState<"checking" | "ready" | "unreachable">("checking");

  useEffect(() => {
    const probeBackend = async () => {
      try {
        await apiRequest<HealthResponse>("/health");
        setBackendStatus("ready");
      } catch {
        setBackendStatus("unreachable");
      }
    };

    void probeBackend();
  }, []);

  useEffect(() => {
    if (user) {
      navigate(resolveDashboardRoute(user.role), { replace: true });
    }
  }, [user, navigate]);

  const onSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setSubmitting(true);
    setError(null);

    try {
      const me = await login(email, password);
      navigate(resolveDashboardRoute(me.role), { replace: true });
    } catch (err) {
      if (err instanceof ApiError && err.kind === "network") {
        setError(`Backend unreachable. Expected API at ${API_BASE_URL}. Start the backend or check the configured API URL.`);
      } else if (err instanceof Error) {
        setError(err.message);
      } else {
        setError("Unable to login with provided credentials.");
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-paper">
      <Navbar />
      <main className="mx-auto grid max-w-6xl gap-8 px-5 py-16 md:grid-cols-2">
        <section className="space-y-4">
          <p className="inline-block rounded-full bg-cyan-100 px-3 py-1 text-xs font-semibold uppercase tracking-[0.17em] text-cyan-700">
            Secure authentication
          </p>
          <h1 className="text-4xl font-semibold text-ink">Role-aware access for voters, admins, and auditors</h1>
          <p className="text-slate-600">
            Phase 2 introduces JWT-based authentication, role-based authorization, protected routes, and operational
            dashboard workflows.
          </p>
          <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-4 text-sm text-slate-600">
            Demo credentials are seeded via backend script. Default password: <strong>Password@123</strong>
          </div>
          {backendStatus === "ready" && (
            <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-700">
              Backend API is reachable at {API_BASE_URL}.
            </div>
          )}
          {backendStatus === "unreachable" && (
            <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
              The backend API is not reachable at {API_BASE_URL}. Start the backend, confirm CORS, or verify the API URL in the frontend environment.
            </div>
          )}
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft">
          <h2 className="mb-4 text-2xl font-semibold text-ink">Sign in to ChainVote</h2>
          <form className="space-y-4" onSubmit={onSubmit}>
            <input
              className="w-full rounded-xl border border-slate-200 px-4 py-3"
              placeholder="Email"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
            <input
              className="w-full rounded-xl border border-slate-200 px-4 py-3"
              placeholder="Password"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
            />
            <button
              className="w-full rounded-xl bg-slateDeep px-4 py-3 font-semibold text-white transition hover:opacity-95 disabled:opacity-60"
              type="submit"
              disabled={submitting}
            >
              {submitting ? "Signing in..." : "Continue to Dashboard"}
            </button>
          </form>
          {error && <p className="mt-3 rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}
        </section>
      </main>
      <Footer />
    </div>
  );
};
