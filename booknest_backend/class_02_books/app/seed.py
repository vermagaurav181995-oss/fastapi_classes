from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Book, User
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


SEED_BOOKS = [
    ("Dune", "Frank Herbert", "Science Fiction", 9.99, 14, 1965, "A desert planet, a priceless spice and a young heir caught in a war between great houses. An epic about power, ecology and prophecy."),
    ("Project Hail Mary", "Andy Weir", "Science Fiction", 14.5, 6, 2021, "A lone astronaut wakes up with no memory and a mission to save Earth. Clever science, humour and an unlikely friendship."),
    ("Neuromancer", "William Gibson", "Science Fiction", 8.25, 2, 1984, "The novel that defined cyberpunk: a washed-up hacker is hired for one last job inside the matrix."),
    ("The Hobbit", "J.R.R. Tolkien", "Fantasy", 10.99, 20, 1937, "Bilbo Baggins leaves his comfortable hole for an adventure with thirteen dwarves, a wizard and a dragon."),
    ("The Name of the Wind", "Patrick Rothfuss", "Fantasy", 12.0, 0, 2007, "Kvothe tells the true story of how a gifted orphan became the most notorious wizard of his age."),
    ("1984", "George Orwell", "Classics", 7.5, 11, 1949, "Big Brother is watching. A chilling picture of surveillance, propaganda and the fight to think freely."),
    ("Pride and Prejudice", "Jane Austen", "Classics", 6.99, 9, 1813, "Elizabeth Bennet and Mr. Darcy trade sharp words in a witty story about manners, money and first impressions."),
    ("Sapiens", "Yuval Noah Harari", "Non-Fiction", 16.99, 7, 2011, "A brief history of humankind, from foraging bands to global empires and the age of algorithms."),
    ("Educated", "Tara Westover", "Non-Fiction", 13.25, 3, 2018, "A memoir of growing up off the grid in Idaho and finding a way out through education."),
    ("Atomic Habits", "James Clear", "Self-Help", 15.0, 25, 2018, "Small changes, remarkable results: a practical framework for building good habits and breaking bad ones."),
    ("The Pragmatic Programmer", "David Thomas & Andrew Hunt", "Technology", 39.99, 5, 1999, "Timeless advice on writing flexible, maintainable code and growing as a software developer."),
    ("Clean Code", "Robert C. Martin", "Technology", 34.5, 8, 2008, "Principles and patterns for writing code that other people can read, change and trust."),
]


def seed_books(db: Session) -> None:
    if db.scalar(select(Book.id).limit(1)) is not None:
        return
    for title, author, genre, price, stock, year, description in SEED_BOOKS:
        db.add(Book(title=title, author=author, genre=genre, price=price, stock=stock, published_year=year, description=description))
    db.commit()


def seed_all(db: Session) -> None:
    seed_users(db)
    seed_books(db)
