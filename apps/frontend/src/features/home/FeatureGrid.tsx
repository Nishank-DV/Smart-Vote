import { FeatureCard } from "../../components/ui/FeatureCard";

const features = [
  {
    icon: "\ud83d\udd12",
    title: "Tamper-Evident Ledger",
    description: "Each record references the previous hash, so even tiny historical changes break integrity checks.",
  },
  {
    icon: "\ud83d\udd0d",
    title: "Auditor Transparency",
    description: "Auditors get a dedicated visibility layer for chain health, anomalies, and verification status.",
  },
  {
    icon: "\u2696\ufe0f",
    title: "Role-Aware Access",
    description: "Architecture already separates responsibilities for voters, administrators, and auditors.",
  },
  {
    icon: "\ud83d\udcc8",
    title: "Integrity Metrics",
    description: "Dashboard shells are ready for future election metrics and cryptographic validation widgets.",
  },
];

export const FeatureGrid = () => (
  <section className="mx-auto max-w-6xl px-5 py-16">
    <div className="grid gap-5 md:grid-cols-2">
      {features.map((feature) => (
        <FeatureCard key={feature.title} icon={feature.icon} title={feature.title} description={feature.description} />
      ))}
    </div>
  </section>
);
