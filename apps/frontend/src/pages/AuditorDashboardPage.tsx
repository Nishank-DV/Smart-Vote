import { useEffect, useState } from "react";

import { useAuth } from "../auth/AuthContext";
import { DashboardShell } from "../components/layout/DashboardShell";
import { apiRequest } from "../lib/api";
import {
  AuditReportPreview,
  AuditorOverview,
  ChainVerificationResponse,
  ElectionAnalyticsResponse,
  ElectionResultResponse,
  LedgerEntrySafe,
  LedgerPageResponse,
  ParticipationRow,
} from "../types/api";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export const AuditorDashboardPage = () => {
  const { token } = useAuth();
  const [overview, setOverview] = useState<AuditorOverview | null>(null);
  const [rows, setRows] = useState<ParticipationRow[]>([]);
  const [selectedElectionId, setSelectedElectionId] = useState<string | null>(null);
  const [verification, setVerification] = useState<ChainVerificationResponse | null>(null);
  const [ledgerEntries, setLedgerEntries] = useState<LedgerEntrySafe[]>([]);
  const [activeEntry, setActiveEntry] = useState<LedgerEntrySafe | null>(null);
  const [onlyInvalid, setOnlyInvalid] = useState(false);
  const [result, setResult] = useState<ElectionResultResponse | null>(null);
  const [analytics, setAnalytics] = useState<ElectionAnalyticsResponse | null>(null);
  const [reportPreview, setReportPreview] = useState<AuditReportPreview | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const load = async () => {
      if (!token) return;
      try {
        const [overviewData, participationData] = await Promise.all([
          apiRequest<AuditorOverview>("/audit/overview", { token }),
          apiRequest<ParticipationRow[]>("/audit/participation", { token }),
        ]);
        setOverview(overviewData);
        setRows(participationData);
        if (!selectedElectionId && participationData.length > 0) {
          setSelectedElectionId(participationData[0].election_id);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load auditor metadata.");
      }
    };

    void load();
  }, [token]);

  useEffect(() => {
    const loadLedger = async () => {
      if (!token || !selectedElectionId) return;
      try {
        const page = await apiRequest<LedgerPageResponse>(
          `/audit/elections/${selectedElectionId}/ledger?page=1&page_size=25&only_invalid=${onlyInvalid ? "true" : "false"}`,
          {
            token,
          }
        );
        const [resultData, analyticsData, reportData] = await Promise.all([
          apiRequest<ElectionResultResponse>(`/elections/${selectedElectionId}/results`, { token }),
          apiRequest<ElectionAnalyticsResponse>(`/elections/${selectedElectionId}/analytics`, { token }),
          apiRequest<AuditReportPreview>(`/audit/elections/${selectedElectionId}/report/preview`, { token }),
        ]);
        setResult(resultData);
        setAnalytics(analyticsData);
        setReportPreview(reportData);
        setLedgerEntries(page.entries);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load ledger entries.");
      }
    };
    void loadLedger();
  }, [token, selectedElectionId, onlyInvalid]);

  const loadLedgerPage = async () => {
    if (!token || !selectedElectionId) return;
    try {
      const page = await apiRequest<LedgerPageResponse>(
        `/audit/elections/${selectedElectionId}/ledger?page=1&page_size=25&only_invalid=${onlyInvalid ? "true" : "false"}`,
        {
          token,
        }
      );
      setLedgerEntries(page.entries);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to refresh ledger entries.");
    }
  };

  const runVerification = async () => {
    if (!token || !selectedElectionId) return;
    try {
      const report = await apiRequest<ChainVerificationResponse>(`/audit/elections/${selectedElectionId}/verify-chain`, {
        method: "POST",
        token,
      });
      setVerification(report);
      await loadLedgerPage();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Chain verification failed.");
    }
  };

  const downloadReport = async (format: "json" | "csv") => {
    if (!token || !selectedElectionId) return;
    try {
      const response = await fetch(`${API_BASE_URL}/audit/elections/${selectedElectionId}/report/export?format=${format}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!response.ok) throw new Error("Failed to export report.");

      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = `chainvote-audit-${selectedElectionId}.${format}`;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to download report.");
    }
  };

  const compactHash = (value: string) => `${value.slice(0, 10)}...${value.slice(-8)}`;

  return (
    <DashboardShell role="auditor" title="Auditor Dashboard">
      <div className="grid gap-4 md:grid-cols-3">
        <article className="rounded-xl border border-slate-200 bg-paper p-4">
          <p className="text-xs uppercase tracking-wide text-slate-500">Total Elections</p>
          <p className="mt-2 text-2xl font-semibold text-ink">{overview?.elections ?? "-"}</p>
        </article>
        <article className="rounded-xl border border-slate-200 bg-paper p-4">
          <p className="text-xs uppercase tracking-wide text-slate-500">Active Elections</p>
          <p className="mt-2 text-2xl font-semibold text-ink">{overview?.active_elections ?? "-"}</p>
        </article>
        <article className="rounded-xl border border-slate-200 bg-paper p-4">
          <p className="text-xs uppercase tracking-wide text-slate-500">Total Votes</p>
          <p className="mt-2 text-2xl font-semibold text-ink">{overview?.total_votes ?? "-"}</p>
        </article>
      </div>

      <section className="mt-6 rounded-2xl border border-slate-200 p-4">
        <h3 className="mb-3 text-lg font-semibold text-ink">Participation by election</h3>
        <div className="overflow-x-auto">
          <table className="min-w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="px-3 py-2">Election</th>
                <th className="px-3 py-2">Status</th>
                <th className="px-3 py-2">Votes</th>
                <th className="px-3 py-2">Distinct Voters</th>
                <th className="px-3 py-2">Options Voted</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.election_id} className="border-b border-slate-100">
                  <td className="px-3 py-2 font-semibold text-ink">{row.election_title}</td>
                  <td className="px-3 py-2 capitalize">{row.status}</td>
                  <td className="px-3 py-2">{row.total_votes}</td>
                  <td className="px-3 py-2">{row.distinct_voters}</td>
                  <td className="px-3 py-2">{row.options_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {rows.length === 0 && <p className="py-4 text-sm text-slate-600">No election metadata available yet.</p>}
        </div>
      </section>

      <section className="mt-6 rounded-2xl border border-slate-200 p-4">
        <h3 className="mb-3 text-lg font-semibold text-ink">Live Metrics</h3>
        <div className="grid gap-4 md:grid-cols-4">
          <article className="rounded-xl border border-slate-200 bg-paper p-4">
            <p className="text-xs uppercase tracking-wide text-slate-500">Votes Cast</p>
            <p className="mt-2 text-2xl font-semibold text-ink">{result?.total_votes_cast ?? 0}</p>
          </article>
          <article className="rounded-xl border border-slate-200 bg-paper p-4">
            <p className="text-xs uppercase tracking-wide text-slate-500">Turnout</p>
            <p className="mt-2 text-2xl font-semibold text-ink">{analytics?.turnout_percentage ?? 0}%</p>
          </article>
          <article className="rounded-xl border border-slate-200 bg-paper p-4">
            <p className="text-xs uppercase tracking-wide text-slate-500">Non Voted</p>
            <p className="mt-2 text-2xl font-semibold text-ink">{analytics?.non_voted_count ?? 0}</p>
          </article>
          <article className="rounded-xl border border-slate-200 bg-paper p-4">
            <p className="text-xs uppercase tracking-wide text-slate-500">Integrity</p>
            <p className="mt-2 text-2xl font-semibold text-ink">{result?.integrity_summary.status ?? "-"}</p>
          </article>
        </div>
      </section>

      <section className="mt-6 rounded-2xl border border-slate-200 p-4">
        <div className="flex flex-wrap items-center gap-2">
          <h3 className="text-lg font-semibold text-ink">Integrity Monitor</h3>
          <select
            className="rounded-lg border border-slate-200 px-3 py-2 text-sm"
            value={selectedElectionId ?? ""}
            onChange={(event) => setSelectedElectionId(event.target.value)}
          >
            {rows.map((row) => (
              <option key={row.election_id} value={row.election_id}>
                {row.election_title}
              </option>
            ))}
          </select>
          <button className="rounded-lg bg-slateDeep px-4 py-2 text-sm font-semibold text-white" onClick={() => void runVerification()}>
            Verify Chain
          </button>
        </div>

        {verification && (
          <div className={`mt-3 rounded-lg px-3 py-2 text-sm ${verification.integrity_status === "valid" ? "bg-emerald-50 text-emerald-700" : "bg-rose-50 text-rose-700"}`}>
            <p>Status: {verification.integrity_status.toUpperCase()}</p>
            <p>Nodes checked: {verification.total_nodes_checked}</p>
            <p>First broken index: {verification.first_corrupted_index ?? "None"}</p>
            <p>Last verified: {new Date(verification.last_verified_at).toLocaleString()}</p>
          </div>
        )}
      </section>

      <section className="mt-6 rounded-2xl border border-slate-200 p-4">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-lg font-semibold text-ink">Privacy-safe Ledger Viewer</h3>
          <label className="flex items-center gap-2 text-sm text-slate-700">
            <input type="checkbox" checked={onlyInvalid} onChange={(event) => setOnlyInvalid(event.target.checked)} />
            Show invalid nodes only
          </label>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="px-3 py-2">Index</th>
                <th className="px-3 py-2">Time</th>
                <th className="px-3 py-2">Previous Hash</th>
                <th className="px-3 py-2">Current Hash</th>
                <th className="px-3 py-2">Status</th>
              </tr>
            </thead>
            <tbody>
              {ledgerEntries.map((entry) => (
                <tr key={entry.chain_index} className="cursor-pointer border-b border-slate-100 hover:bg-paper" onClick={() => setActiveEntry(entry)}>
                  <td className="px-3 py-2">{entry.chain_index}</td>
                  <td className="px-3 py-2">{new Date(entry.submitted_at).toLocaleString()}</td>
                  <td className="px-3 py-2 font-mono text-xs">{compactHash(entry.previous_hash)}</td>
                  <td className="px-3 py-2 font-mono text-xs">{compactHash(entry.current_hash)}</td>
                  <td className="px-3 py-2">
                    <span className={`rounded-full px-2 py-1 text-xs font-semibold ${entry.is_chain_valid ? "bg-emerald-100 text-emerald-700" : "bg-rose-100 text-rose-700"}`}>
                      {entry.is_chain_valid ? "Valid" : "Corrupted"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {ledgerEntries.length === 0 && <p className="py-3 text-sm text-slate-600">No ledger entries available for this filter.</p>}
        </div>

        {activeEntry && (
          <div className="mt-3 rounded-lg border border-slate-200 bg-paper p-3 text-xs">
            <p className="font-semibold text-ink">Ledger node #{activeEntry.chain_index}</p>
            <p className="break-all font-mono">Transaction: {activeEntry.transaction_hash}</p>
            <p className="break-all font-mono">Voter ref: {activeEntry.anonymized_voter_ref}</p>
          </div>
        )}
      </section>

      <section className="mt-6 rounded-2xl border border-slate-200 p-4">
        <h3 className="mb-3 text-lg font-semibold text-ink">Audit Report Preview</h3>
        {reportPreview ? (
          <div className="space-y-2 text-sm text-slate-700">
            <p>Hash: <span className="font-mono text-xs">{reportPreview.report_hash}</span></p>
            <p>Generated: {new Date(reportPreview.generated_at).toLocaleString()}</p>
            <p>Election: {reportPreview.election_title} ({reportPreview.election_status})</p>
            <p>Votes: {reportPreview.total_votes_cast} | Turnout: {reportPreview.turnout_percentage}%</p>
            <p>Ledger entries: {reportPreview.ledger_entries_count}</p>
            <p>Integrity: {reportPreview.integrity_summary.status}</p>
          </div>
        ) : (
          <p className="text-sm text-slate-600">Select an election to generate preview.</p>
        )}
        <div className="mt-3 flex gap-2">
          <button className="rounded-lg bg-auditBlue px-4 py-2 text-sm font-semibold text-white" onClick={() => void downloadReport("json")}>Download JSON</button>
          <button className="rounded-lg bg-slateDeep px-4 py-2 text-sm font-semibold text-white" onClick={() => void downloadReport("csv")}>Download CSV</button>
        </div>
      </section>

      {error && <p className="mt-4 rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}
    </DashboardShell>
  );
};
