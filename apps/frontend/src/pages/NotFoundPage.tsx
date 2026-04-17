import { Link } from "react-router-dom";

export const NotFoundPage = () => (
  <main className="flex min-h-screen items-center justify-center bg-paper px-4">
    <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center shadow-soft">
      <h1 className="mb-2 text-3xl font-semibold text-ink">Page not found</h1>
      <p className="mb-4 text-slate-600">The requested route is not available in the current project phase.</p>
      <Link className="rounded-xl bg-slateDeep px-4 py-2 font-semibold text-white" to="/">
        Return home
      </Link>
    </div>
  </main>
);
