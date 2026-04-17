import hashlib
import json
from datetime import datetime, timezone

from app.core.config import settings
from app.models.vote import Vote
from app.schemas.audit import ChainVerificationResponse


class LedgerService:
    """Cryptographic ledger operations for vote chain generation and verification."""

    @staticmethod
    def _sha256(data: str) -> str:
        return hashlib.sha256(data.encode("utf-8")).hexdigest()

    @staticmethod
    def anonymize_voter_reference(election_id: str, voter_id: str) -> str:
        base = f"{election_id}:{voter_id}:{settings.RECEIPT_SECRET_KEY}"
        return LedgerService._sha256(base)

    @staticmethod
    def build_vote_payload(
        election_id: str,
        anonymized_voter_ref: str,
        selected_option_id: str,
        submitted_at: datetime,
        previous_hash: str,
        chain_index: int,
        nonce: str,
    ) -> str:
        # Deterministic JSON serialization ensures stable cryptographic digest inputs.
        normalized_timestamp = (
            submitted_at.replace(tzinfo=timezone.utc)
            if submitted_at.tzinfo is None
            else submitted_at.astimezone(timezone.utc)
        )
        payload = {
            "chain_index": chain_index,
            "election_id": election_id,
            "nonce": nonce,
            "previous_hash": previous_hash,
            "selected_option_id": selected_option_id,
            "submitted_at": normalized_timestamp.isoformat(),
            "voter_ref": anonymized_voter_ref,
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)

    @staticmethod
    def compute_current_hash(
        election_id: str,
        anonymized_voter_ref: str,
        selected_option_id: str,
        submitted_at: datetime,
        previous_hash: str,
        chain_index: int,
        nonce: str,
    ) -> str:
        serialized = LedgerService.build_vote_payload(
            election_id=election_id,
            anonymized_voter_ref=anonymized_voter_ref,
            selected_option_id=selected_option_id,
            submitted_at=submitted_at,
            previous_hash=previous_hash,
            chain_index=chain_index,
            nonce=nonce,
        )
        return LedgerService._sha256(serialized)

    @staticmethod
    def compute_transaction_hash(election_id: str, current_hash: str, nonce: str, chain_index: int) -> str:
        receipt_source = f"{election_id}:{chain_index}:{current_hash}:{nonce}:{settings.RECEIPT_SECRET_KEY}"
        return LedgerService._sha256(receipt_source)

    @staticmethod
    def verify_chain(election_id: str, votes: list[Vote]) -> ChainVerificationResponse:
        corrupted_indices: list[int] = []
        first_corrupted_index: int | None = None
        expected_index = 0
        expected_previous_hash = settings.CHAIN_GENESIS_PREVIOUS_HASH

        sorted_votes = sorted(votes, key=lambda item: item.chain_index)
        for vote in sorted_votes:
            node_valid = True

            if vote.chain_index != expected_index:
                node_valid = False

            if vote.previous_hash != expected_previous_hash:
                node_valid = False

            recalculated = LedgerService.compute_current_hash(
                election_id=vote.election_id,
                anonymized_voter_ref=vote.anonymized_voter_ref,
                selected_option_id=vote.selected_option_id,
                submitted_at=vote.submitted_at,
                previous_hash=vote.previous_hash,
                chain_index=vote.chain_index,
                nonce=vote.nonce,
            )
            if recalculated != vote.current_hash:
                node_valid = False

            if not node_valid:
                corrupted_indices.append(vote.chain_index)
                if first_corrupted_index is None:
                    first_corrupted_index = vote.chain_index

            expected_index += 1
            expected_previous_hash = vote.current_hash

        integrity_status = "valid" if not corrupted_indices else "invalid"
        message = "Ledger chain is valid." if integrity_status == "valid" else "Ledger tampering or inconsistency detected."

        return ChainVerificationResponse(
            election_id=election_id,
            total_nodes_checked=len(sorted_votes),
            integrity_status=integrity_status,
            first_corrupted_index=first_corrupted_index,
            corrupted_indices=corrupted_indices,
            message=message,
            last_verified_at=datetime.now(timezone.utc),
        )
