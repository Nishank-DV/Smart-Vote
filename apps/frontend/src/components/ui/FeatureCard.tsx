interface FeatureCardProps {
  title: string;
  description: string;
  icon: string;
}

export const FeatureCard = ({ title, description, icon }: FeatureCardProps) => (
  <article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft transition hover:-translate-y-1 hover:border-tealTrust/40">
    <div className="mb-4 inline-flex h-11 w-11 items-center justify-center rounded-xl bg-tealTrust/10 text-xl">
      {icon}
    </div>
    <h3 className="mb-2 text-xl font-semibold text-ink">{title}</h3>
    <p className="text-slate-600">{description}</p>
  </article>
);
