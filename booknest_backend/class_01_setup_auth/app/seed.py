from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.security import hash_password

SEED_USERS = [
    {"email": "admin@booknest.dev", "full_name": "Ada Admin", "password": "admin123", "role": "admin", "days_ago": 180},
    {"email": "reader@booknest.dev", "full_name": "Riya Reader", "password": "reader123", "role": "user", "days_ago": 60},
    {"email": "sam@booknest.dev", "full_name": "Sam Patel", "password": "sam12345", "role": "user", "days_ago": 21},
]


def seed_users(db: Session) -> None:
    if db.scalar(select(User.id).limit(1)) is not None:
        return
    now = datetime.now(timezone.utc)
    for row in SEED_USERS:
        db.add(
            User(
                email=row["email"],
                full_name=row["full_name"],
                hashed_password=hash_password(row["password"]),
                role=row["role"],
                created_at=now - timedelta(days=row["days_ago"]),
            )
        )
    db.commit()


def seed_all(db: Session) -> None:
    seed_users(db)
