from datetime import date

import pytest

NEW_BOOK = {
    "title": "Piranesi",
    "author": "Susanna Clarke",
    "genre": "Fantasy",
    "description": "A house of endless halls.",
    "price": 11.5,
    "stock": 6,
    "published_year": 2020,
}


def titles(response):
    return [b["title"] for b in response.json()["items"]]


def test_list_default_page(client):
    response = client.get("/books")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 12
    assert body["page"] == 1 and body["size"] == 8 and body["pages"] == 2
    assert len(body["items"]) == 8
    assert body["items"][0]["title"] == "1984"
    assert body["items"][0]["avg_rating"] == 0 and body["items"][0]["review_count"] == 0


def test_list_second_page(client):
    body = client.get("/books", params={"page": 2}).json()
    assert len(body["items"]) == 4
    assert body["items"][-1]["title"] == "The Pragmatic Programmer"


def test_page_past_the_end_is_empty(client):
    body = client.get("/books", params={"page": 9}).json()
    assert body["items"] == [] and body["total"] == 12


@pytest.mark.parametrize("term, expected", [("dune", ["Dune"]), ("ORWELL", ["1984"]), ("  the  ", None)])
def test_search_title_or_author(client, term, expected):
    response = client.get("/books", params={"search": term, "size": 50})
    if expected:
        assert titles(response) == expected
    else:
        assert all("the" in (b["title"] + b["author"]).lower() for b in response.json()["items"])


def test_no_results_still_has_one_page(client):
    body = client.get("/books", params={"search": "zzzz"}).json()
    assert body == {"items": [], "total": 0, "page": 1, "size": 8, "pages": 1}


def test_filter_genre(client):
    assert titles(client.get("/books", params={"genre": "Technology"})) == ["Clean Code", "The Pragmatic Programmer"]


def test_filter_in_stock(client):
    body = client.get("/books", params={"in_stock": "true", "size": 50}).json()
    assert body["total"] == 11
    assert "The Name of the Wind" not in [b["title"] for b in body["items"]]


@pytest.mark.parametrize(
    "sort, first",
    [("-title", "The Pragmatic Programmer"), ("price", "Pride and Prejudice"), ("-price", "The Pragmatic Programmer"), ("-published_year", "Project Hail Mary"), ("published_year", "Pride and Prejudice")],
)
def test_sort(client, sort, first):
    assert titles(client.get("/books", params={"sort": sort}))[0] == first


def test_sort_by_rating_is_accepted(client):
    assert client.get("/books", params={"sort": "-rating", "size": 4}).status_code == 200


@pytest.mark.parametrize("params", [{"sort": "author"}, {"page": 0}, {"size": 0}, {"size": 51}, {"in_stock": "maybe"}])
def test_bad_query_params(client, params):
    assert client.get("/books", params=params).status_code == 422


def test_genres(client):
    assert client.get("/books/genres").json() == ["Classics", "Fantasy", "Non-Fiction", "Science Fiction", "Self-Help", "Technology"]


def test_get_book(client):
    body = client.get("/books/1").json()
    assert body["title"] == "Dune" and body["stock"] == 14 and body["published_year"] == 1965


def test_get_missing_book(client):
    response = client.get("/books/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Book not found"}


def test_get_book_bad_id(client):
    response = client.get("/books/abc")
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "book_id"]


def test_create_book_as_admin(client, admin_headers):
    response = client.post("/books", json=NEW_BOOK, headers=admin_headers)
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 13 and body["avg_rating"] == 0
    assert client.get("/books").json()["total"] == 13


def test_create_book_rounds_price_and_trims(client, admin_headers):
    body = client.post("/books", json={**NEW_BOOK, "title": "  Piranesi  ", "price": 11.499}, headers=admin_headers).json()
    assert body["title"] == "Piranesi" and body["price"] == 11.5


def test_create_book_description_optional(client, admin_headers):
    payload = {k: v for k, v in NEW_BOOK.items() if k != "description"}
    assert client.post("/books", json=payload, headers=admin_headers).json()["description"] == ""


def test_new_genre_appears_in_genres(client, admin_headers):
    client.post("/books", json={**NEW_BOOK, "genre": "Poetry"}, headers=admin_headers)
    assert "Poetry" in client.get("/books/genres").json()


def test_create_book_as_user_is_forbidden(client, reader_headers):
    response = client.post("/books", json=NEW_BOOK, headers=reader_headers)
    assert response.status_code == 403
    assert response.json() == {"detail": "Not enough permissions"}


def test_create_book_without_token(client):
    assert client.post("/books", json=NEW_BOOK).status_code == 401


@pytest.mark.parametrize(
    "change, field",
    [
        ({"title": ""}, "title"),
        ({"title": "x" * 201}, "title"),
        ({"price": 0}, "price"),
        ({"stock": -1}, "stock"),
        ({"stock": 1.5}, "stock"),
        ({"published_year": 999}, "published_year"),
        ({"published_year": date.today().year + 1}, "published_year"),
        ({"description": "x" * 2001}, "description"),
    ],
)
def test_create_book_validation(client, admin_headers, change, field):
    response = client.post("/books", json={**NEW_BOOK, **change}, headers=admin_headers)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


def test_create_book_missing_fields(client, admin_headers):
    response = client.post("/books", json={"title": "Only a title"}, headers=admin_headers)
    missing = {e["loc"][1] for e in response.json()["detail"]}
    assert missing == {"author", "genre", "price", "stock", "published_year"}


def test_update_book_partial(client, admin_headers):
    response = client.patch("/books/1", json={"price": 8.99, "stock": 20}, headers=admin_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["price"] == 8.99 and body["stock"] == 20 and body["title"] == "Dune"


def test_update_book_validation(client, admin_headers):
    assert client.patch("/books/1", json={"price": -5}, headers=admin_headers).status_code == 422


def test_update_book_ignores_null(client, admin_headers):
    assert client.patch("/books/1", json={"title": None}, headers=admin_headers).json()["title"] == "Dune"


def test_update_missing_book(client, admin_headers):
    assert client.patch("/books/999", json={"price": 1}, headers=admin_headers).status_code == 404


def test_update_book_as_user(client, reader_headers):
    assert client.patch("/books/1", json={"price": 1}, headers=reader_headers).status_code == 403


def test_delete_book(client, admin_headers):
    response = client.delete("/books/1", headers=admin_headers)
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/books/1").status_code == 404


def test_delete_missing_book(client, admin_headers):
    assert client.delete("/books/999", headers=admin_headers).status_code == 404


def test_delete_book_as_user(client, reader_headers):
    assert client.delete("/books/1", headers=reader_headers).status_code == 403
