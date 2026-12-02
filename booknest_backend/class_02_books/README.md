# Class 2: Books catalog

```bash
cp .env.example .env
fastapi dev app/main.py
pytest -v
```

If you ran Class 1 before, delete `booknest.db` first so the books table is created and seeded.

## New endpoints

| # | Method | Path | Access |
|---|---|---|---|
| 6 | GET | `/books` | public |
| 7 | GET | `/books/genres` | public |
| 8 | GET | `/books/{book_id}` | public |
| 9 | POST | `/books` | admin |
| 10 | PATCH | `/books/{book_id}` | admin |
| 11 | DELETE | `/books/{book_id}` | admin |

`GET /books` query params: `search`, `genre`, `in_stock`, `sort` (`title`, `price`, `rating`, `published_year`, prefix `-` for descending), `page`, `size`.

`avg_rating` and `review_count` are always 0 until Class 3 adds reviews.

## Check it in the React app

- Log in as reader. The Books page shows "12 books in the catalog" across 2 pages.
- Search "orwell", filter by genre, sort by price.
- Log in as admin and add a book. A price of 0 or a future year is rejected.
- Edit the stock to 2. The detail page shows "Only 2 left".
- Delete the book. `/books/<id>` then shows "Book not found".
- Reviews, orders and dashboard stats still show "Not Found".

## What changed since Class 1

```
app/models.py         + Book
app/schemas.py        + BookCreate, BookUpdate, BookOut, BookFilters, Page
app/security.py       + require_role, AdminUser
app/seed.py           + 12 seed books
app/routers/books.py  new
app/main.py           includes the books router
tests/test_books.py   new
```
