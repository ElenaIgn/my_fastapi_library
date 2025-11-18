from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_create_book():
    response = client.post("/books/", json={
        "title": "Dune",
        "author": "Frank Herbert",
        "year": 1965,
        "isbn": "9780441172719"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Dune"


def test_get_books():
    response = client.get("/books/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_book_not_found():
    response = client.get("/books/999")
    assert response.status_code == 404
    assert response.json()["error"] == "Книга не найдена"