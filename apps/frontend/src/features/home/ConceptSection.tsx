import { SectionHeader } from "../../components/ui/SectionHeader";

export const ConceptSection = () => (
  <section id="concept" className="mx-auto max-w-6xl space-y-8 px-5 py-16">
    <SectionHeader
      eyebrow="Cryptographic foundation"
      title="How hash-chained voting builds trust"
      subtitle="Instead of storing isolated rows, each vote points to the previous vote hash. A mismatch signals tampering instantly."
    />

    <div className="grid gap-4 md:grid-cols-3">
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
        <p className="mb-2 text-xs uppercase tracking-widest text-slate-500">Step 1</p>
        <h3 className="mb-2 text-lg font-semibold text-ink">Capture vote event</h3>
        <p className="text-sm text-slate-600">The system records normalized vote metadata with strict validation and role context.</p>
      </div>
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
        <p className="mb-2 text-xs uppercase tracking-widest text-slate-500">Step 2</p>
        <h3 className="mb-2 text-lg font-semibold text-ink">Generate chain hash</h3>
        <p className="text-sm text-slate-600">
          A SHA-256 digest will combine current vote data and previous hash in later phases.
        </p>
      </div>
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
        <p className="mb-2 text-xs uppercase tracking-widest text-slate-500">Step 3</p>
        <h3 className="mb-2 text-lg font-semibold text-ink">Continuously verify</h3>
        <p className="text-sm text-slate-600">
          Auditors and admins can verify continuity and investigate any detected ledger break.
        </p>
      </div>
    </div>
  </section>
);
