import { Link } from "react-router-dom";

export const HeroSection = () => (
  <section className="relative overflow-hidden bg-mesh-grid text-white">
    <div className="grid-lines absolute inset-0 opacity-20" />
    <div className="relative mx-auto grid max-w-6xl gap-10 px-5 py-20 md:grid-cols-[1.1fr_0.9fr] md:py-24">
      <div className="space-y-6">
        <p className="inline-block rounded-full border border-white/30 px-3 py-1 text-xs uppercase tracking-[0.2em] text-slate-100">
          Trust-first digital voting
        </p>
        <h1 className="text-4xl font-semibold leading-tight md:text-6xl">
          Every vote is chained, traceable, and tamper-evident.
        </h1>
        <p className="max-w-xl text-base text-slate-100/90 md:text-lg">
          ChainVote links each vote record to the previous one using cryptographic hashes, creating a ledger where
          unauthorized changes are immediately detectable.
        </p>
        <div className="flex flex-wrap gap-3">
          <Link
            to="/login"
            className="rounded-xl bg-mintSignal px-5 py-3 text-sm font-semibold text-slateDeep transition hover:brightness-95"
          >
            Explore Demo
          </Link>
          <a
            href="#concept"
            className="rounded-xl border border-white/35 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
          >
            How It Works
          </a>
        </div>
      </div>
      <div className="rounded-2xl border border-white/20 bg-white/10 p-5 backdrop-blur-sm">
        <p className="mb-4 text-sm uppercase tracking-[0.18em] text-mintSignal">Integrity Snapshot</p>
        <div className="space-y-3">
          <div className="rounded-xl bg-white/10 p-4">
            <p className="text-xs text-slate-200">Ledger continuity</p>
            <p className="text-2xl font-semibold">100% verified</p>
          </div>
          <div className="rounded-xl bg-white/10 p-4">
            <p className="text-xs text-slate-200">Tamper alerts</p>
            <p className="text-2xl font-semibold">0 active incidents</p>
          </div>
          <div className="rounded-xl bg-white/10 p-4">
            <p className="text-xs text-slate-200">Auditor view latency</p>
            <p className="text-2xl font-semibold">Near real-time</p>
          </div>
        </div>
      </div>
    </div>
  </section>
);
