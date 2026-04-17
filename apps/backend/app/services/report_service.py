import csv
import hashlib
import io
import json
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.election import Election
from app.models.vote import Vote
from app.schemas.audit import LedgerEntrySafe
from app.schemas.report import AuditReportPreview
from app.services.results_service import ResultsService


class ReportService:
    @staticmethod
    def _get_election(db: Session, election_id: str) -> Election:
        election = db.get(Election, election_id)
        if election is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Election not found.")
        return election

    @staticmethod
    def build_report_payload(db: Session, election_id: str) -> dict:
        election = ReportService._get_election(db, election_id)
        result = ResultsService.get_election_results(db, election_id)
        analytics = ResultsService.get_election_analytics(db, election_id)

        votes = db.query(Vote).filter(Vote.election_id == election_id).order_by(Vote.chain_index.asc()).all()
        ledger_entries = [
            LedgerEntrySafe(
                chain_index=item.chain_index,
                submitted_at=item.submitted_at,
                previous_hash=item.previous_hash,
                current_hash=item.current_hash,
                transaction_hash=item.transaction_hash,
                anonymized_voter_ref=item.anonymized_voter_ref,
                is_chain_valid=item.is_chain_valid,
            ).model_dump(mode="json")
            for item in votes
        ]

        generated_at = datetime.now(timezone.utc).isoformat()
        payload = {
            "generated_at": generated_at,
            "election": {
                "id": election.id,
                "title": election.title,
                "status": election.status.value,
                "start_time": election.start_time.isoformat() if election.start_time else None,
                "end_time": election.end_time.isoformat() if election.end_time else None,
            },
            "results": result.model_dump(mode="json"),
            "analytics": analytics.model_dump(mode="json"),
            "ledger_summary": {
                "entries_count": len(ledger_entries),
                "integrity_status": result.integrity_summary.status,
                "first_corrupted_index": result.integrity_summary.first_corrupted_index,
                "corrupted_indices": result.integrity_summary.corrupted_indices,
            },
            "ledger_entries": ledger_entries,
            "privacy_note": "Voter identity and ballot details are not exposed in this report.",
        }

        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        payload["report_hash"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        return payload

    @staticmethod
    def preview_report(db: Session, election_id: str) -> AuditReportPreview:
        payload = ReportService.build_report_payload(db, election_id)
        election = ReportService._get_election(db, election_id)
        results = payload["results"]

        return AuditReportPreview(
            report_hash=payload["report_hash"],
            generated_at=datetime.fromisoformat(payload["generated_at"]),
            election_id=payload["election"]["id"],
            election_title=payload["election"]["title"],
            election_status=election.status,
            total_votes_cast=results["total_votes_cast"],
            turnout_percentage=results["turnout_percentage"],
            integrity_summary=results["integrity_summary"],
            candidate_tally=results["candidate_tally"],
            ledger_entries_count=payload["ledger_summary"]["entries_count"],
            notes="This report is privacy-safe and integrity-aware for audit demonstration.",
        )

    @staticmethod
    def export_json(db: Session, election_id: str) -> str:
        payload = ReportService.build_report_payload(db, election_id)
        return json.dumps(payload, indent=2, ensure_ascii=True)

    @staticmethod
    def export_csv(db: Session, election_id: str) -> str:
        payload = ReportService.build_report_payload(db, election_id)

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(["section", "key", "value"])
        writer.writerow(["election", "id", payload["election"]["id"]])
        writer.writerow(["election", "title", payload["election"]["title"]])
        writer.writerow(["election", "status", payload["election"]["status"]])
        writer.writerow(["report", "generated_at", payload["generated_at"]])
        writer.writerow(["report", "report_hash", payload["report_hash"]])

        writer.writerow([])
        writer.writerow(["candidate_tally", "candidate", "votes", "percentage"])
        for item in payload["results"]["candidate_tally"]:
            writer.writerow(["candidate_tally", item["candidate_name"], item["votes"], item["percentage"]])

        writer.writerow([])
        writer.writerow(["ledger", "chain_index", "submitted_at", "is_chain_valid"])
        for entry in payload["ledger_entries"]:
            writer.writerow(["ledger", entry["chain_index"], entry["submitted_at"], entry["is_chain_valid"]])

        return output.getvalue()
