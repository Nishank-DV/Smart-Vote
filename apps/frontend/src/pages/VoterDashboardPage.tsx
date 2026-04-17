import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { DashboardShell } from "../components/layout/DashboardShell";
import { apiRequest } from "../lib/api";
import { ElectionDetail, ElectionResultResponse, ReceiptVerifyResponse, VoteSubmitResponse, VoterElectionCard } from "../types/api";

export const VoterDashboardPage = () => {
  const { token } = useAuth();
  const [elections, setElections] = useState<VoterElectionCard[]>([]);
  const [selectedElectionId, setSelectedElectionId] = useState<string | null>(null);
  const [selectedCandidateId, setSelectedCandidateId] = useState<string | null>(null);
  const [electionDetail, setElectionDetail] = useState<ElectionDetail | null>(null);
  const [result, setResult] = useState<ElectionResultResponse | null>(null);
  const [loadingElections, setLoadingElections] = useState(false);
  const [loadingDetail, setLoadingDetail] = useState(false);
  const [loadingResults, setLoadingResults] = useState(false);
  const [submittingVote, setSubmittingVote] = useState(false);
  const [receipt, setReceipt] = useState<VoteSubmitResponse | null>(null);
  const [receiptInput, setReceiptInput] = useState("");
  const [receiptResult, setReceiptResult] = useState<ReceiptVerifyResponse | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const selectedElection = useMemo(
    () => elections.find((item) => item.election_id === selectedElectionId) ?? null,
    [elections, selectedElectionId]
  );

  const loadElections = async () => {
    if (!token) return;
    setLoadingElections(true);
    try {
      const data = await apiRequest<VoterElectionCard[]>("/votes/my-elections", { token });
      setElections(data);
      if (!selectedElectionId || !data.some((item) => item.election_id === selectedElectionId)) {
        setSelectedElectionId(data.length > 0 ? data[0].election_id : null);
      }
    } finally {
      setLoadingElections(false);
    }
  };

  const loadElectionContext = async (electionId: string) => {
    if (!token) return;

    setLoadingDetail(true);
    setLoadingResults(true);
    try {
      const [detail, tally] = await Promise.all([
        apiRequest<ElectionDetail>(`/elections/${electionId}`, { token }),
        apiRequest<ElectionResultResponse>(`/elections/${electionId}/results`, { token }),
      ]);
      setElectionDetail(detail);
      setResult(tally);
    } finally {
      setLoadingDetail(false);
      setLoadingResults(false);
    }
  };

  useEffect(() => {
    void loadElections();
  }, [token]);

  useEffect(() => {
    setSelectedCandidateId(null);
    setError(null);
    setMessage(null);
    if (!selectedElectionId) {
      setElectionDetail(null);
      setResult(null);
      return;
    }

    void loadElectionContext(selectedElectionId);
  }, [token, selectedElectionId]);

  useEffect(() => {
    if (selectedElection?.has_voted) {
      setSelectedCandidateId(null);
    }
  }, [selectedElection?.has_voted]);

  const submitVote = async () => {
    if (!token || !selectedElectionId || !selectedCandidateId || selectedElection?.has_voted) return;
    setSubmittingVote(true);
    setError(null);
    setMessage(null);
    setReceiptResult(null);

    try {
      const response = await apiRequest<VoteSubmitResponse>("/votes", {
        method: "POST",
        token,
        body: JSON.stringify({ election_id: selectedElectionId, selected_option_id: selectedCandidateId }),
      });
      setMessage(`Vote recorded at ${new Date(response.submitted_at).toLocaleString()}.`);
      setReceipt(response);
      setReceiptInput(response.transaction_receipt_hash);
      await loadElections();
      await loadElectionContext(selectedElectionId);
      setSelectedCandidateId(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Vote submission failed.");
    } finally {
      setSubmittingVote(false);
    }
  };

  const copyReceipt = async () => {
    if (!receipt?.transaction_receipt_hash) return;
    await navigator.clipboard.writeText(receipt.transaction_receipt_hash);
    setMessage("Transaction receipt copied to clipboard.");
  };

  const verifyReceipt = async () => {
    if (!token || !selectedElectionId || !receiptInput.trim()) return;
    setError(null);
    try {
      const verify = await apiRequest<ReceiptVerifyResponse>("/votes/receipts/verify", {
        method: "POST",
        token,
        body: JSON.stringify({
          election_id: selectedElectionId,
          transaction_receipt_hash: receiptInput.trim(),
        }),
      });
      setReceiptResult(verify);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Receipt verification failed.");
    }
  };

  return (
    <DashboardShell role="voter" title="Voter Dashboard">
      <div className="grid gap-4 md:grid-cols-4">
        <article className="rounded-xl border border-slate-200 bg-paper p-4">
          <p className="text-xs uppercase tracking-wide text-slate-500">Active Elections</p>
          <p className="mt-2 text-2xl font-semibold text-ink">{elections.length}</p>
        </article>
        <article className="rounded-xl border border-slate-200 bg-paper p-4">
          <p className="text-xs uppercase tracking-wide text-slate-500">Votes Recorded</p>
          <p className="mt-2 text-2xl font-semibold text-ink">{elections.filter((item) => item.has_voted).length}</p>
        </article>
        <article className="rounded-xl border border-slate-200 bg-paper p-4">
          <p className="text-xs uppercase tracking-wide text-slate-500">Current Leader</p>
          <p className="mt-2 text-lg font-semibold text-ink">
            {!result || result.total_votes_cast === 0
              ? "No votes yet"
              : result.is_tie
                ? `Tie at ${result.leading_vote_count} votes`
                : `${result.leading_candidate_name} (${result.leading_vote_count})`}
          </p>
        </article>
        <article className="rounded-xl border border-slate-200 bg-paper p-4">
          <p className="text-xs uppercase tracking-wide text-slate-500">Ledger Receipt</p>
          <p className="mt-2 text-2xl font-semibold text-ink">{receipt ? `#${receipt.chain_index}` : "Not issued"}</p>
        </article>
      </div>

      <section className="mt-4 rounded-2xl border border-tealTrust/30 bg-tealTrust/5 p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-lg font-semibold text-ink">Ready to vote?</h3>
            <p className="text-sm text-slate-600">Use the dedicated voting page to pick a candidate and submit your ballot.</p>
          </div>
          <Link
            to="/dashboard/voter/cast-vote"
            className="rounded-lg bg-tealTrust px-4 py-2 text-sm font-semibold text-white transition hover:opacity-90"
          >
            Go to Cast Vote
          </Link>
        </div>
      </section>

      <div className="mt-6 grid gap-5 lg:grid-cols-[320px_1fr]">
        <section className="rounded-2xl border border-slate-200 p-4">
          <h3 className="mb-3 text-lg font-semibold text-ink">Your active elections</h3>
          {loadingElections && <p className="text-sm text-slate-600">Loading elections...</p>}
          {!loadingElections && elections.length === 0 && <p className="text-sm text-slate-600">No active elections are available right now.</p>}
          <div className="space-y-2">
            {elections.map((item) => (
              <button
                key={item.election_id}
                className={`w-full rounded-xl border px-3 py-3 text-left ${
                  selectedElectionId === item.election_id ? "border-tealTrust bg-tealTrust/5" : "border-slate-200"
                }`}
                onClick={() => setSelectedElectionId(item.election_id)}
              >
                <p className="font-semibold text-ink">{item.title}</p>
                <p className="text-xs text-slate-600">{item.has_voted ? "Vote recorded" : "Vote pending"}</p>
              </button>
            ))}
          </div>
        </section>

        <section className="rounded-2xl border border-slate-200 p-4">
          <h3 className="text-lg font-semibold text-ink">Election ballot</h3>
          {!selectedElectionId && <p className="mt-3 text-sm text-slate-600">Select an election to view options.</p>}
          {loadingDetail && <p className="mt-3 text-sm text-slate-600">Loading ballot details...</p>}
          {!loadingDetail && electionDetail && (
            <>
              <p className="mt-2 text-sm text-slate-600">{electionDetail.description}</p>
              <p className="mt-2 text-xs uppercase tracking-wide text-slate-500">Status: {electionDetail.status}</p>

              <fieldset className="mt-4 space-y-3">
                <legend className="mb-2 text-sm font-semibold text-ink">Select one candidate</legend>
                {electionDetail.candidates.length === 0 && <p className="text-sm text-slate-600">No candidates are configured for this election yet.</p>}
                {electionDetail.candidates.map((candidate) => (
                  <label
                    key={candidate.id}
                    className={`block cursor-pointer rounded-xl border p-4 transition ${
                      selectedCandidateId === candidate.id ? "border-tealTrust bg-tealTrust/5" : "border-slate-200"
                    } ${selectedElection?.has_voted ? "cursor-not-allowed opacity-70" : ""}`}
                  >
                    <div className="flex items-start gap-3">
                      <input
                        type="radio"
                        name="candidate"
                        className="mt-1"
                        checked={selectedCandidateId === candidate.id}
                        onChange={() => setSelectedCandidateId(candidate.id)}
                        disabled={Boolean(selectedElection?.has_voted)}
                      />
                      <div>
                        <p className="font-semibold text-ink">{candidate.name}</p>
                        <p className="text-sm text-slate-600">{candidate.description}</p>
                        {candidate.symbol && <p className="mt-1 text-xs uppercase text-slate-500">Symbol: {candidate.symbol}</p>}
                      </div>
                    </div>
                  </label>
                ))}
              </fieldset>

              <button
                className="mt-4 rounded-lg bg-slateDeep px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
                disabled={Boolean(selectedElection?.has_voted) || submittingVote || !selectedCandidateId}
                onClick={() => void submitVote()}
              >
                {selectedElection?.has_voted ? "Already Voted" : submittingVote ? "Submitting Vote..." : "Submit Vote"}
              </button>
            </>
          )}

          {message && <p className="mt-4 rounded-lg bg-emerald-50 px-3 py-2 text-sm text-emerald-700">{message}</p>}
          {error && <p className="mt-4 rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}
        </section>
      </div>

      <section className="mt-6 rounded-2xl border border-slate-200 p-4">
        <div className="mb-3 flex items-center justify-between gap-2">
          <h3 className="text-lg font-semibold text-ink">Live Results</h3>
          <button
            className="rounded-lg border border-slate-200 px-3 py-1 text-sm text-slate-700 hover:bg-paper"
            onClick={() => selectedElectionId && void loadElectionContext(selectedElectionId)}
            disabled={!selectedElectionId || loadingResults}
          >
            {loadingResults ? "Refreshing..." : "Refresh"}
          </button>
        </div>
        {!result && <p className="text-sm text-slate-600">Select an election to view live results.</p>}
        {result && (
          <>
            <p className="text-sm text-slate-600">
              Votes cast: <strong>{result.total_votes_cast}</strong> | Turnout: <strong>{result.turnout_percentage}%</strong>
            </p>
            <div className="mt-3 space-y-3">
              {result.candidate_tally.map((item) => {
                const isLeader = !result.is_tie && item.candidate_id === result.leading_candidate_id && item.votes > 0;
                return (
                  <div key={item.candidate_id} className={`rounded-lg border p-3 ${isLeader ? "border-emerald-300 bg-emerald-50" : "border-slate-200"}`}>
                    <div className="mb-1 flex items-center justify-between text-sm">
                      <span className="font-semibold text-ink">
                        {item.candidate_name}
                        {isLeader ? " (Leading)" : ""}
                      </span>
                      <span className="text-slate-600">{item.votes} votes ({item.percentage}%)</span>
                    </div>
                    <div className="h-3 rounded-full bg-slate-200">
                      <div className="h-3 rounded-full bg-tealTrust" style={{ width: `${Math.max(item.percentage, 2)}%` }} />
                    </div>
                  </div>
                );
              })}
              {result.candidate_tally.length === 0 && <p className="text-sm text-slate-600">No result data available yet.</p>}
            </div>
          </>
        )}
      </section>

      <section className="mt-6 grid gap-5 lg:grid-cols-2">
        <article className="rounded-2xl border border-slate-200 p-4">
          <h3 className="text-lg font-semibold text-ink">Digital Transaction Receipt</h3>
          <p className="mt-2 text-sm text-slate-600">
            This receipt confirms your vote is present in the election ledger without revealing your vote choice.
          </p>
          <div className="mt-3 rounded-xl bg-paper p-3">
            <p className="break-all font-mono text-sm text-ink">{receipt?.transaction_receipt_hash ?? "Receipt will appear after vote submission."}</p>
          </div>
          <button
            className="mt-3 rounded-lg bg-auditBlue px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
            onClick={() => void copyReceipt()}
            disabled={!receipt}
          >
            Copy Receipt
          </button>
        </article>

        <article className="rounded-2xl border border-slate-200 p-4">
          <h3 className="text-lg font-semibold text-ink">Verify Receipt</h3>
          <p className="mt-2 text-sm text-slate-600">Paste a transaction receipt hash to confirm presence in the ledger.</p>
          <input
            className="mt-3 w-full rounded-lg border border-slate-200 px-3 py-2 font-mono text-sm"
            placeholder="Paste transaction receipt hash"
            value={receiptInput}
            onChange={(event) => setReceiptInput(event.target.value)}
          />
          <button className="mt-3 rounded-lg bg-slateDeep px-4 py-2 text-sm font-semibold text-white" onClick={() => void verifyReceipt()}>
            Verify
          </button>

          {receiptResult && (
            <div
              className={`mt-3 rounded-lg px-3 py-2 text-sm ${receiptResult.exists_in_ledger ? "bg-emerald-50 text-emerald-700" : "bg-amber-50 text-amber-700"}`}
            >
              <p>{receiptResult.message}</p>
              {receiptResult.exists_in_ledger && (
                <p>
                  Chain index: {receiptResult.chain_index} | Recorded at: {receiptResult.submitted_at ? new Date(receiptResult.submitted_at).toLocaleString() : "-"}
                </p>
              )}
            </div>
          )}
        </article>
      </section>
    </DashboardShell>
  );
};
