export type DashboardRole = "voter" | "admin" | "auditor";

export interface MetricCard {
  title: string;
  value: string;
  trend: string;
  status: "stable" | "attention" | "good";
}
