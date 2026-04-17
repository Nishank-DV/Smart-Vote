import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { DashboardShell } from "../components/layout/DashboardShell";
import { apiRequest } from "../lib/api";
import { ElectionDetail, VoteSubmitResponse, VoterElectionCard } from "../types/api";

export const CastVotePage = () => {
  const { token } = useAuth();

  const [elections, setElections] = useState<VoterElectionCard[]>([]);
  const [selectedElectionId, setSelectedElectionId] = useState<string | null>(null);
  const [selectedCandidateId, setSelectedCandidateId] = useState<string | null>(null);
  const [electionDetail, setElectionDetail] = useState<ElectionDetail | null>(null);
  const [submittingVote, setSubmittingVote] = useState(false);
  const [loading, setLoading] = useState(false);
  const [receipt, setReceipt] = useState<VoteSubmitResponse | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const selectedElection = useMemo(
    () => elections.find((item) => item.election_id === selectedElectionId) ?? null,
    [elections, selectedElectionId]
  );

  const loadElections = async () => {
    if (!token) return;
    setLoading(true);
    setError(null);
    try {
      const data = await apiRequest<VoterElectionCard[]>("/votes/my-elections", { token });
      setElections(data);
      if (!selectedElectionId || !data.some((item) => item.election_id === selectedElectionId)) {
        setSelectedElectionId(data.length > 0 ? data[0].election_id : null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load elections.");
    } finally {
      setLoading(false);
    }
  };

  const loadElectionDetail = async (electionId: string) => {
    if (!token) return;
    setLoading(true);
    setError(null);
    try {
      const detail = await apiRequest<ElectionDetail>(`/elections/${electionId}`, { token });
      setElectionDetail(detail);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load election details.");
      setElectionDetail(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadElections();
  }, [token]);

  useEffect(() => {
    setSelectedCandidateId(null);
    setReceipt(null);
    setMessage(null);
    if (!selectedElectionId) {
      setElectionDetail(null);
      return;
    }
    void loadElectionDetail(selectedElectionId);
  }, [selectedElectionId, token]);

  const submitVote = async () => {
    if (!token || !selectedElectionId || !selectedCandidateId || selectedElection?.has_voted) return;

    setSubmittingVote(true);
    setError(null);
    setMessage(null);
    try {
      const response = await apiRequest<VoteSubmitResponse>("/votes", {
        method: "POST",
        token,
        body: JSON.stringify({
          election_id: selectedElectionId,
          selected_option_id: selectedCandidateId,
        }),
      });
      setReceipt(response);
      setMessage("Vote submitted successfully. Your receipt is shown below.");
      await loadElections();
      await loadElectionDetail(selectedElectionId);
      setSelectedCandidateId(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Vote submission failed.");
    } finally {
      setSubmittingVote(false);
    }
  };

  return (
    <DashboardShell role="voter" title="Cast Vote">
      <section className="rounded-2xl border border-slate-200 p-5">
        <h3 className="text-xl font-semibold text-ink">Cast your vote</h3>
        <p className="mt-2 text-sm text-slate-600">
          Choose an active election, select one candidate, then submit your vote.
        </p>

        {loading && <p className="mt-4 text-sm text-slate-600">Loading...</p>}

        {!loading && elections.length === 0 && (
          <div className="mt-4 rounded-lg bg-amber-50 px-4 py-3 text-sm text-amber-800">
            No active election is available for voting right now. Ask admin to activate an election with candidates.
          </div>
        )}

        {elections.length > 0 && (
          <div className="mt-4 space-y-3">
            <label className="text-sm font-semibold text-ink" htmlFor="election-select">
              Active election
            </label>
            <select
              id="election-select"
              className="w-full rounded-lg border border-slate-200 px-3 py-2"
              value={selectedElectionId ?? ""}
              onChange={(event) => setSelectedElectionId(event.target.value || null)}
            >
              {elections.map((item) => (
                <option key={item.election_id} value={item.election_id}>
                  {item.title} {item.has_voted ? "(already voted)" : ""}
                </option>
              ))}
            </select>

            {selectedElection?.has_voted && (
              <p className="rounded-lg bg-emerald-50 px-3 py-2 text-sm text-emerald-700">
                You have already voted in this election.
              </p>
            )}

            {electionDetail && (
              <>
                <div className="rounded-xl bg-paper p-3 text-sm text-slate-700">
                  <p className="font-semibold text-ink">{electionDetail.title}</p>
                  <p className="mt-1">{electionDetail.description}</p>
                </div>

                <fieldset className="space-y-3">
                  <legend className="text-sm font-semibold text-ink">Select candidate</legend>
                  {electionDetail.candidates.length === 0 && (
                    <p className="text-sm text-slate-600">No candidates found in this election.</p>
                  )}
                  {electionDetail.candidates.map((candidate) => (
                    <label
                      key={candidate.id}
                      className={`block rounded-xl border p-4 ${
                        selectedCandidateId === candidate.id ? "border-tealTrust bg-tealTrust/5" : "border-slate-200"
                      } ${selectedElection?.has_voted ? "opacity-60" : ""}`}
                    >
                      <div className="flex items-start gap-3">
                        <input
                          type="radio"
                          name="candidate"
                          checked={selectedCandidateId === candidate.id}
                          onChange={() => setSelectedCandidateId(candidate.id)}
                          disabled={Boolean(selectedElection?.has_voted)}
                        />
                        <div>
                          <p className="font-semibold text-ink">{candidate.name}</p>
                          <p className="text-sm text-slate-600">{candidate.description}</p>
                        </div>
                      </div>
                    </label>
                  ))}
                </fieldset>

                <button
                  className="rounded-lg bg-slateDeep px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
                  onClick={() => void submitVote()}
                  disabled={Boolean(selectedElection?.has_voted) || !selectedCandidateId || submittingVote}
                >
                  {selectedElection?.has_voted ? "Already Voted" : submittingVote ? "Submitting..." : "Submit Vote"}
                </button>
              </>
            )}
          </div>
        )}

        {receipt && (
          <div className="mt-4 rounded-lg bg-emerald-50 px-4 py-3 text-sm text-emerald-800">
            <p className="font-semibold">Receipt generated</p>
            <p className="mt-1 break-all font-mono">{receipt.transaction_receipt_hash}</p>
            <p className="mt-2">
              You can verify it from <Link className="font-semibold underline" to="/dashboard/voter/verify-receipt">Verify Receipt</Link>.
            </p>
          </div>
        )}

        {message && <p className="mt-4 rounded-lg bg-emerald-50 px-4 py-3 text-sm text-emerald-700">{message}</p>}
        {error && <p className="mt-4 rounded-lg bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</p>}
      </section>
    </DashboardShell>
  );
};
