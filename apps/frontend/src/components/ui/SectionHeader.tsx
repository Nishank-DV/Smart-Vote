interface SectionHeaderProps {
  eyebrow: string;
  title: string;
  subtitle: string;
}

export const SectionHeader = ({ eyebrow, title, subtitle }: SectionHeaderProps) => (
  <div className="max-w-3xl space-y-3">
    <p className="inline-block rounded-full bg-cyan-100 px-3 py-1 text-xs font-semibold uppercase tracking-[0.18em] text-cyan-700">
      {eyebrow}
    </p>
    <h2 className="text-3xl font-semibold text-ink md:text-4xl">{title}</h2>
    <p className="text-base text-slate-600 md:text-lg">{subtitle}</p>
  </div>
);
