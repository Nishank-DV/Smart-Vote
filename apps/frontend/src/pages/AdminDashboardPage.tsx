import { FormEvent, useEffect, useMemo, useState } from "react";

import { useAuth } from "../auth/AuthContext";
import { DashboardShell } from "../components/layout/DashboardShell";
import { apiRequest } from "../lib/api";
import {
  AuditReportPreview,
  Candidate,
  ChainVerificationResponse,
  Election,
  ElectionAnalyticsResponse,
  ElectionDetail,
  ElectionResultResponse,
} from "../types/api";

interface UserCard {
  id: string;
  full_name: string;
  email: string;
  role: "voter" | "admin" | "auditor";
  is_active: boolean;
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

export const AdminDashboardPage = () => {
  const { token } = useAuth();

  const [elections, setElections] = useState<Election[]>([]);
  const [eligibleVoters, setEligibleVoters] = useState<UserCard[]>([]);
  const [selectedElectionId, setSelectedElectionId] = useState<string | null>(null);
  const [selectedElection, setSelectedElection] = useState<ElectionDetail | null>(null);
  const [candidateName, setCandidateName] = useState("");
  const [candidateDescription, setCandidateDescription] = useState("");
  const [verification, setVerification] = useState<ChainVerificationResponse | null>(null);
  const [result, setResult] = useState<ElectionResultResponse | null>(null);
  const [analytics, setAnalytics] = useState<ElectionAnalyticsResponse | null>(null);
  const [reportPreview, setReportPreview] = useState<AuditReportPreview | null>(null);
  const [tamperIndex, setTamperIndex] = useState("0");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [startTime, setStartTime] = useState("");
  const [endTime, setEndTime] = useState("");

  const [newUserName, setNewUserName] = useState("");
  const [newUserEmail, setNewUserEmail] = useState("");
  const [newUserPassword, setNewUserPassword] = useState("Password@123");
  const [newUserRole, setNewUserRole] = useState<"voter" | "admin" | "auditor">("voter");

  const draftCount = useMemo(() => elections.filter((election) => election.status === "draft").length, [elections]);
  const activeCount = useMemo(() => elections.filter((election) => election.status === "active").length, [elections]);
  const closedCount = useMemo(() => elections.filter((election) => election.status === "closed").length, [elections]);

  const loadBaseData = async () => {
    if (!token) return;
    const [electionsData, votersData] = await Promise.all([
      apiRequest<Election[]>("/elections", { token }),
      apiRequest<UserCard[]>("/users/eligible-voters", { token }),
    ]);
    setElections(electionsData);
    setEligibleVoters(votersData);

    if (!selectedElectionId && electionsData.length > 0) {
      setSelectedElectionId(electionsData[0].id);
    }
  };

  useEffect(() => {
    void loadBaseData();
  }, [token]);

  useEffect(() => {
    const loadElectionInsights = async () => {
      if (!token || !selectedElectionId) return;
      try {
        const [detail, tally, turnout, report] = await Promise.all([
          apiRequest<ElectionDetail>(`/elections/${selectedElectionId}`, { token }),
          apiRequest<ElectionResultResponse>(`/elections/${selectedElectionId}/results`, { token }),
          apiRequest<ElectionAnalyticsResponse>(`/elections/${selectedElectionId}/analytics`, { token }),
          apiRequest<AuditReportPreview>(`/audit/elections/${selectedElectionId}/report/preview`, { token }),
        ]);
        setSelectedElection(detail);
        setResult(tally);
        setAnalytics(turnout);
        setReportPreview(report);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load election insights.");
      }
    };

    void loadElectionInsights();
  }, [token, selectedElectionId]);

  const onCreateElection = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!token) return;

    setError(null);
    setMessage(null);

    const normalizedTitle = title.trim();
    const normalizedDescription = description.trim();

    if (normalizedTitle.length < 3) {
      setError("Election title must be at least 3 characters.");
      return;
    }
    if (normalizedDescription.length < 10) {
      setError("Election description must be at least 10 characters.");
      return;
    }
    if (!startTime || !endTime) {
      setError("Start time and end time are required.");
      return;
    }

    const startAt = new Date(startTime);
    const endAt = new Date(endTime);
    if (Number.isNaN(startAt.getTime()) || Number.isNaN(endAt.getTime())) {
      setError("Invalid date/time format. Please reselect start and end time.");
      return;
    }
    if (startAt >= endAt) {
      setError("Start time must be earlier than end time.");
      return;
    }

    try {
      await apiRequest<Election>("/elections", {
        method: "POST",
        token,
        body: JSON.stringify({
          title: normalizedTitle,
          description: normalizedDescription,
          start_time: startAt.toISOString(),
          end_time: endAt.toISOString(),
        }),
      });
      setTitle("");
      setDescription("");
      setStartTime("");
      setEndTime("");
      setMessage("Election created successfully.");
      await loadBaseData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to create election.");
    }
  };

  const onCreateUser = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!token) return;

    setError(null);
    setMessage(null);
    try {
      await apiRequest<UserCard>("/users", {
        method: "POST",
        token,
        body: JSON.stringify({
          full_name: newUserName,
          email: newUserEmail,
          password: newUserPassword,
          role: newUserRole,
          is_active: true,
        }),
      });
      setNewUserName("");
      setNewUserEmail("");
      setNewUserRole("voter");
      setMessage("User created successfully.");
      await loadBaseData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to create user.");
    }
  };

  const addCandidate = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!token || !selectedElectionId) return;

    setError(null);
    setMessage(null);

    if (selectedElection?.status === "closed") {
      setError("Cannot add candidates to a closed election.");
      return;
    }

    const normalizedName = candidateName.trim();
    const normalizedDescription = candidateDescription.trim();
    if (normalizedName.length < 2) {
      setError("Candidate name must be at least 2 characters.");
      return;
    }
    if (normalizedDescription.length < 5) {
      setError("Candidate description must be at least 5 characters.");
      return;
    }

    try {
      await apiRequest<Candidate>(`/elections/${selectedElectionId}/candidates`, {
        method: "POST",
        token,
        body: JSON.stringify({ name: normalizedName, description: normalizedDescription, symbol: null }),
      });
      setCandidateName("");
      setCandidateDescription("");
      setMessage("Candidate added.");
      await loadBaseData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add candidate.");
    }
  };

  const runElectionAction = async (action: "activate" | "close") => {
    if (!token || !selectedElectionId) return;
    try {
      await apiRequest<Election>(`/elections/${selectedElectionId}/${action}`, { method: "POST", token });
      setMessage(`Election ${action}d successfully.`);
      await loadBaseData();
    } catch (err) {
      setError(err instanceof Error ? err.message : `Could not ${action} election.`);
    }
  };

  const verifyChain = async () => {
    if (!token || !selectedElectionId) return;
    setError(null);
    try {
      const response = await apiRequest<ChainVerificationResponse>(`/audit/elections/${selectedElectionId}/verify-chain`, {
        method: "POST",
        token,
      });
      setVerification(response);
      setMessage(response.message);
      const tally = await apiRequest<ElectionResultResponse>(`/elections/${selectedElectionId}/results`, { token });
      setResult(tally);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to verify chain.");
    }
  };

  const simulateTamper = async () => {
    if (!token || !selectedElectionId) return;
    setError(null);
    try {
      await apiRequest(`/audit/elections/${selectedElectionId}/tamper`, {
        method: "POST",
        token,
        body: JSON.stringify({ chain_index: Number(tamperIndex), tamper_field: "current_hash" }),
      });
      setMessage("Tamper simulation applied. Re-run verification to detect corruption.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Tamper simulation failed.");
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

  return (
    <DashboardShell role="admin" title="Admin Dashboard">
      <div className="grid gap-4 md:grid-cols-4">
        <article className="rounded-xl border border-slate-200 bg-paper p-4">
          <p className="text-xs uppercase tracking-wide text-slate-500">Total Elections</p>
          <p className="mt-2 text-2xl font-semibold text-ink">{elections.length}</p>
        </article>
        <article className="rounded-xl border border-slate-200 bg-paper p-4">
          <p className="text-xs uppercase tracking-wide text-slate-500">Draft</p>
          <p className="mt-2 text-2xl font-semibold text-ink">{draftCount}</p>
        </article>
        <article className="rounded-xl border border-slate-200 bg-paper p-4">
          <p className="text-xs uppercase tracking-wide text-slate-500">Active</p>
          <p className="mt-2 text-2xl font-semibold text-ink">{activeCount}</p>
        </article>
        <article className="rounded-xl border border-slate-200 bg-paper p-4">
          <p className="text-xs uppercase tracking-wide text-slate-500">Closed</p>
          <p className="mt-2 text-2xl font-semibold text-ink">{closedCount}</p>
        </article>
      </div>

      <section className="mt-6 rounded-2xl border border-slate-200 p-4">
        <h3 className="mb-3 text-lg font-semibold text-ink">Live Tally and Turnout</h3>
        <div className="grid gap-4 md:grid-cols-3">
          <article className="rounded-xl border border-slate-200 bg-paper p-4">
            <p className="text-xs uppercase tracking-wide text-slate-500">Votes Cast</p>
            <p className="mt-2 text-2xl font-semibold text-ink">{result?.total_votes_cast ?? 0}</p>
          </article>
          <article className="rounded-xl border border-slate-200 bg-paper p-4">
            <p className="text-xs uppercase tracking-wide text-slate-500">Turnout</p>
            <p className="mt-2 text-2xl font-semibold text-ink">{analytics?.turnout_percentage ?? 0}%</p>
          </article>
          <article className="rounded-xl border border-slate-200 bg-paper p-4">
            <p className="text-xs uppercase tracking-wide text-slate-500">Integrity</p>
            <p className="mt-2 text-2xl font-semibold text-ink">{result?.integrity_summary.status ?? "-"}</p>
          </article>
        </div>

        <div className="mt-4 space-y-3">
          {(result?.candidate_tally ?? []).map((item) => (
            <div key={item.candidate_id}>
              <div className="mb-1 flex items-center justify-between text-sm">
                <span className="font-semibold text-ink">{item.candidate_name}</span>
                <span className="text-slate-600">{item.votes} votes ({item.percentage}%)</span>
              </div>
              <div className="h-3 rounded-full bg-slate-200">
                <div className="h-3 rounded-full bg-tealTrust" style={{ width: `${Math.max(item.percentage, 2)}%` }} />
              </div>
            </div>
          ))}
          {(!result || result.candidate_tally.length === 0) && <p className="text-sm text-slate-600">No tally data available yet.</p>}
        </div>
      </section>

      <section className="mt-6 rounded-2xl border border-slate-200 p-4">
        <h3 className="mb-3 text-lg font-semibold text-ink">Election Operations</h3>
        <div className="grid gap-4 lg:grid-cols-[280px_1fr]">
          <div className="space-y-2">
            {elections.map((election) => (
              <button
                key={election.id}
                className={`w-full rounded-lg border px-3 py-2 text-left ${selectedElectionId === election.id ? "border-tealTrust bg-tealTrust/5" : "border-slate-200"}`}
                onClick={() => setSelectedElectionId(election.id)}
              >
                <p className="font-semibold text-ink">{election.title}</p>
                <p className="text-xs uppercase text-slate-500">{election.status}</p>
              </button>
            ))}
          </div>

          <div className="space-y-4 rounded-xl border border-slate-200 p-4">
            {!selectedElection && <p className="text-sm text-slate-600">Select an election to manage.</p>}
            {selectedElection && (
              <>
                <div className="flex flex-wrap items-center gap-2">
                  <h4 className="text-xl font-semibold text-ink">{selectedElection.title}</h4>
                  <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold uppercase text-slate-700">{selectedElection.status}</span>
                </div>
                <p className="text-sm text-slate-600">{selectedElection.description}</p>
                <div className="flex flex-wrap gap-2">
                  <button className="rounded-lg bg-emerald-600 px-3 py-2 text-sm font-semibold text-white disabled:opacity-50" disabled={selectedElection.status !== "draft"} onClick={() => void runElectionAction("activate")}>Activate</button>
                  <button className="rounded-lg bg-rose-600 px-3 py-2 text-sm font-semibold text-white disabled:opacity-50" disabled={selectedElection.status === "closed"} onClick={() => void runElectionAction("close")}>Close</button>
                </div>

                <form className="space-y-2 rounded-xl border border-slate-200 p-3" onSubmit={addCandidate}>
                  <h5 className="font-semibold text-ink">Add Candidate</h5>
                  {selectedElection.status === "closed" && (
                    <p className="text-xs text-amber-700">This election is closed. Candidate updates are disabled.</p>
                  )}
                  <input className="w-full rounded-lg border border-slate-200 px-3 py-2" placeholder="Candidate name" value={candidateName} onChange={(event) => setCandidateName(event.target.value)} required />
                  <textarea className="w-full rounded-lg border border-slate-200 px-3 py-2" placeholder="Candidate description" value={candidateDescription} onChange={(event) => setCandidateDescription(event.target.value)} required />
                  <button className="rounded-lg bg-slateDeep px-3 py-2 text-sm font-semibold text-white disabled:opacity-50" type="submit" disabled={selectedElection.status === "closed"}>Add Candidate</button>
                </form>
              </>
            )}
          </div>
        </div>
      </section>

      <section className="mt-6 grid gap-6 xl:grid-cols-[1fr_1fr]">
        <article className="rounded-2xl border border-slate-200 p-4">
          <h3 className="mb-3 text-lg font-semibold text-ink">Integrity Monitor</h3>
          <div className="flex flex-wrap items-center gap-2">
            <button className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white" onClick={() => void verifyChain()}>Run Verification</button>
            <input className="rounded-lg border border-slate-200 px-3 py-2 text-sm" value={tamperIndex} onChange={(event) => setTamperIndex(event.target.value)} placeholder="Chain index" />
            <button className="rounded-lg bg-rose-600 px-4 py-2 text-sm font-semibold text-white" onClick={() => void simulateTamper()}>Demo Tamper</button>
          </div>
          {verification && (
            <div className={`mt-3 rounded-lg px-3 py-2 text-sm ${verification.integrity_status === "valid" ? "bg-emerald-50 text-emerald-700" : "bg-rose-50 text-rose-700"}`}>
              <p>Status: {verification.integrity_status.toUpperCase()}</p>
              <p>Nodes checked: {verification.total_nodes_checked}</p>
              <p>First corrupted index: {verification.first_corrupted_index ?? "None"}</p>
              <p>Last verified: {new Date(verification.last_verified_at).toLocaleString()}</p>
            </div>
          )}
        </article>

        <article className="rounded-2xl border border-slate-200 p-4">
          <h3 className="mb-3 text-lg font-semibold text-ink">Audit Report</h3>
          {reportPreview ? (
            <div className="space-y-2 text-sm text-slate-700">
              <p>Report hash: <span className="font-mono text-xs">{reportPreview.report_hash}</span></p>
              <p>Generated: {new Date(reportPreview.generated_at).toLocaleString()}</p>
              <p>Votes: {reportPreview.total_votes_cast} | Turnout: {reportPreview.turnout_percentage}%</p>
              <p>Integrity: {reportPreview.integrity_summary.status}</p>
            </div>
          ) : (
            <p className="text-sm text-slate-600">Select an election to preview report data.</p>
          )}
          <div className="mt-3 flex gap-2">
            <button className="rounded-lg bg-auditBlue px-4 py-2 text-sm font-semibold text-white" onClick={() => void downloadReport("json")}>Download JSON</button>
            <button className="rounded-lg bg-slateDeep px-4 py-2 text-sm font-semibold text-white" onClick={() => void downloadReport("csv")}>Download CSV</button>
          </div>
        </article>
      </section>

      <section className="mt-6 grid gap-6 xl:grid-cols-[1fr_1fr]">
        <section className="rounded-2xl border border-slate-200 p-4">
          <h3 className="mb-3 text-lg font-semibold text-ink">Create Election</h3>
          <form className="space-y-3" onSubmit={onCreateElection}>
            <input className="w-full rounded-lg border border-slate-200 px-3 py-2" placeholder="Election title" value={title} onChange={(event) => setTitle(event.target.value)} required />
            <textarea className="w-full rounded-lg border border-slate-200 px-3 py-2" placeholder="Election description" value={description} onChange={(event) => setDescription(event.target.value)} required />
            <div className="grid gap-3 sm:grid-cols-2">
              <input className="rounded-lg border border-slate-200 px-3 py-2" type="datetime-local" value={startTime} onChange={(event) => setStartTime(event.target.value)} required />
              <input className="rounded-lg border border-slate-200 px-3 py-2" type="datetime-local" value={endTime} onChange={(event) => setEndTime(event.target.value)} required />
            </div>
            <button className="rounded-lg bg-slateDeep px-4 py-2 font-semibold text-white" type="submit">Create Election</button>
          </form>
        </section>

        <section className="rounded-2xl border border-slate-200 p-4">
          <h3 className="mb-3 text-lg font-semibold text-ink">User Management</h3>
          <form className="space-y-3" onSubmit={onCreateUser}>
            <input className="w-full rounded-lg border border-slate-200 px-3 py-2" placeholder="Full name" value={newUserName} onChange={(event) => setNewUserName(event.target.value)} required />
            <input className="w-full rounded-lg border border-slate-200 px-3 py-2" type="email" placeholder="Email" value={newUserEmail} onChange={(event) => setNewUserEmail(event.target.value)} required />
            <input className="w-full rounded-lg border border-slate-200 px-3 py-2" type="password" placeholder="Password" value={newUserPassword} onChange={(event) => setNewUserPassword(event.target.value)} required />
            <select className="w-full rounded-lg border border-slate-200 px-3 py-2" value={newUserRole} onChange={(event) => setNewUserRole(event.target.value as "voter" | "admin" | "auditor") }>
              <option value="voter">Voter</option>
              <option value="admin">Admin</option>
              <option value="auditor">Auditor</option>
            </select>
            <button className="rounded-lg bg-auditBlue px-4 py-2 font-semibold text-white" type="submit">Create User</button>
          </form>
          <div className="mt-4">
            <h4 className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-500">Eligible voters</h4>
            <div className="max-h-36 space-y-2 overflow-auto">
              {eligibleVoters.map((voter) => (
                <div key={voter.id} className="rounded-lg bg-paper px-3 py-2 text-sm">
                  <p className="font-semibold text-ink">{voter.full_name}</p>
                  <p className="text-slate-600">{voter.email}</p>
                </div>
              ))}
            </div>
          </div>
        </section>
      </section>

      {message && <p className="mt-4 rounded-lg bg-emerald-50 px-3 py-2 text-sm text-emerald-700">{message}</p>}
      {error && <p className="mt-4 rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}
    </DashboardShell>
  );
};
