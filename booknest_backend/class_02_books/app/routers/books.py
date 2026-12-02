from math import ceil
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, literal, or_, select

from app.database import SessionDep
from app.models import Book
from app.schemas import BookCreate, BookFilters, BookOut, BookUpdate, Page
from app.security import AdminUser

router = APIRouter(prefix="/books", tags=["books"])

SORT_COLUMNS = {
    "title": Book.title,
    "price": Book.price,
    "rating": literal(0),
    "published_year": Book.published_year,
}


def get_book_or_404(db: SessionDep, book_id: int) -> Book:
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book


@router.get("", response_model=Page[BookOut])
def list_books(filters: Annotated[BookFilters, Query()], db: SessionDep):
    query = select(Book)
    if filters.search and filters.search.strip():
        pattern = f"%{filters.search.strip()}%"
        query = query.where(or_(Book.title.ilike(pattern), Book.author.ilike(pattern)))
    if filters.genre:
        query = query.where(Book.genre == filters.genre)
    if filters.in_stock:
        query = query.where(Book.stock > 0)

    total = db.scalar(select(func.count()).select_from(query.subquery()))

    column = SORT_COLUMNS[filters.sort.lstrip("-")]
    order = column.desc() if filters.sort.startswith("-") else column.asc()
    query = query.order_by(order, Book.id).offset((filters.page - 1) * filters.size).limit(filters.size)

    return Page[BookOut](
        items=db.scalars(query).all(),
        total=total,
        page=filters.page,
        size=filters.size,
        pages=max(1, ceil(total / filters.size)),
    )


@router.get("/genres", response_model=list[str])
def list_genres(db: SessionDep):
    return db.scalars(select(Book.genre).distinct().order_by(Book.genre)).all()


@router.get("/{book_id}", response_model=BookOut)
def get_book(book_id: int, db: SessionDep):
    return get_book_or_404(db, book_id)


@router.post("", response_model=BookOut, status_code=status.HTTP_201_CREATED)
def create_book(data: BookCreate, db: SessionDep, admin: AdminUser):
    book = Book(**data.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


@router.patch("/{book_id}", response_model=BookOut)
def update_book(book_id: int, data: BookUpdate, db: SessionDep, admin: AdminUser):
    book = get_book_or_404(db, book_id)
    for field, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(book, field, value)
    db.commit()
    db.refresh(book)
    return book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int, db: SessionDep, admin: AdminUser):
    book = get_book_or_404(db, book_id)
    db.delete(book)
    db.commit()
