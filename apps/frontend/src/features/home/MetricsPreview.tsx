const fakeSeries = [72, 76, 78, 81, 84, 88, 92, 95];

export const MetricsPreview = () => (
  <section className="mx-auto max-w-6xl px-5 pb-20">
    <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.17em] text-slate-500">Future Integrity Widgets</p>
          <h3 className="text-2xl font-semibold text-ink">Verification and election telemetry</h3>
        </div>
        <span className="rounded-full bg-auditBlue/10 px-3 py-1 text-xs font-semibold text-auditBlue">Coming in Phase 3</span>
      </div>

      <div className="grid gap-6 md:grid-cols-[1.2fr_0.8fr]">
        <div className="rounded-xl border border-slate-200 p-4">
          <p className="mb-4 text-sm font-semibold text-slate-600">Ledger integrity trend</p>
          <div className="flex h-44 items-end gap-2">
            {fakeSeries.map((value, index) => (
              <div key={index} className="flex flex-1 flex-col justify-end">
                <div style={{ height: `${value}%` }} className="rounded-t-md bg-gradient-to-t from-tealTrust to-mintSignal" />
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-3">
          <div className="rounded-xl border border-slate-200 bg-paper p-4">
            <p className="text-xs uppercase text-slate-500">Verification Queue</p>
            <p className="text-2xl font-semibold text-ink">18 checks pending</p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-paper p-4">
            <p className="text-xs uppercase text-slate-500">Consensus confidence</p>
            <p className="text-2xl font-semibold text-ink">99.2%</p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-paper p-4">
            <p className="text-xs uppercase text-slate-500">Audit trail readiness</p>
            <p className="text-2xl font-semibold text-ink">Active</p>
          </div>
        </div>
      </div>
    </div>
  </section>
);
