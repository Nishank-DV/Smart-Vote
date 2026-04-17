from datetime import datetime, timedelta, timezone

from app.core.enums import ElectionStatus
from app.core.roles import UserRole
from app.db.session import SessionLocal
from app.models.candidate import Candidate
from app.models.election import Election
from app.models.user import User
from app.services.security import hash_password


def seed_users() -> dict[str, str]:
    db = SessionLocal()
    try:
        user_ids: dict[str, str] = {}
        fixtures = [
            ("admin@chainvote.local", "ChainVote Admin", UserRole.ADMIN),
            ("auditor@chainvote.local", "ChainVote Auditor", UserRole.AUDITOR),
            ("voter1@chainvote.local", "Aarav Voter", UserRole.VOTER),
            ("voter2@chainvote.local", "Diya Voter", UserRole.VOTER),
            ("voter3@chainvote.local", "Ishan Voter", UserRole.VOTER),
        ]

        for email, full_name, role in fixtures:
            user = db.query(User).filter(User.email == email).first()
            if user is None:
                user = User(
                    email=email,
                    full_name=full_name,
                    role=role,
                    is_active=True,
                    hashed_password=hash_password("Password@123"),
                )
                db.add(user)
                db.flush()
            user_ids[email] = user.id

        db.commit()
        return user_ids
    finally:
        db.close()


def seed_election(admin_id: str) -> None:
    db = SessionLocal()
    try:
        existing = db.query(Election).filter(Election.title == "Student Council Election 2026").first()
        if existing is not None:
            return

        election = Election(
            title="Student Council Election 2026",
            description="Demo election used to showcase ChainVote Phase 2 workflows.",
            status=ElectionStatus.ACTIVE,
            start_time=datetime.now(timezone.utc) - timedelta(hours=1),
            end_time=datetime.now(timezone.utc) + timedelta(days=1),
            created_by=admin_id,
        )
        db.add(election)
        db.flush()

        candidates = [
            Candidate(
                election_id=election.id,
                name="Nisha Sharma",
                description="Focus on digital inclusion and transparent campus governance.",
                symbol="compass",
            ),
            Candidate(
                election_id=election.id,
                name="Rahul Verma",
                description="Focus on student welfare, accountability, and open reporting.",
                symbol="shield",
            ),
        ]
        db.add_all(candidates)
        db.commit()
    finally:
        db.close()


def main() -> None:
    user_ids = seed_users()
    seed_election(admin_id=user_ids["admin@chainvote.local"])
    print("Seeded demo users and election.")
    print("Default password for all demo users: Password@123")


if __name__ == "__main__":
    main()
