import { useState } from "react";

import { useAuth } from "../auth/AuthContext";
import { DashboardShell } from "../components/layout/DashboardShell";
import { apiRequest } from "../lib/api";
import { ReceiptVerifyResponse } from "../types/api";

export const ReceiptVerificationPage = () => {
  const { token } = useAuth();

  const [electionId, setElectionId] = useState("");
  const [receiptHash, setReceiptHash] = useState("");
  const [result, setResult] = useState<ReceiptVerifyResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const verify = async () => {
    if (!token || !electionId.trim() || !receiptHash.trim()) return;
    setError(null);
    setResult(null);

    try {
      const response = await apiRequest<ReceiptVerifyResponse>("/votes/receipts/verify", {
        method: "POST",
        token,
        body: JSON.stringify({ election_id: electionId.trim(), transaction_receipt_hash: receiptHash.trim() }),
      });
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Receipt verification failed.");
    }
  };

  return (
    <DashboardShell role="voter" title="Receipt Verification">
      <section className="rounded-2xl border border-slate-200 p-5">
        <h3 className="text-xl font-semibold text-ink">Verify your vote receipt</h3>
        <p className="mt-2 text-sm text-slate-600">
          Receipt verification confirms ledger inclusion while preserving ballot privacy.
        </p>

        <div className="mt-4 space-y-3">
          <input
            className="w-full rounded-lg border border-slate-200 px-3 py-2"
            placeholder="Election ID"
            value={electionId}
            onChange={(event) => setElectionId(event.target.value)}
          />
          <textarea
            className="w-full rounded-lg border border-slate-200 px-3 py-2 font-mono text-sm"
            placeholder="Transaction receipt hash"
            value={receiptHash}
            onChange={(event) => setReceiptHash(event.target.value)}
          />
          <button className="rounded-lg bg-slateDeep px-4 py-2 font-semibold text-white" onClick={() => void verify()}>
            Verify Receipt
          </button>
        </div>

        {result && (
          <div className={`mt-4 rounded-lg px-3 py-2 text-sm ${result.exists_in_ledger ? "bg-emerald-50 text-emerald-700" : "bg-amber-50 text-amber-700"}`}>
            <p>{result.message}</p>
            {result.exists_in_ledger && (
              <p>
                Included in chain index {result.chain_index} at {result.submitted_at ? new Date(result.submitted_at).toLocaleString() : "-"}.
              </p>
            )}
          </div>
        )}

        {error && <p className="mt-4 rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}
      </section>
    </DashboardShell>
  );
};
