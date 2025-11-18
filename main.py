from fastapi import FastAPI, Query
from routers.books import router as books_router
from models.book_models import Book, BookCreate, BookResponse
from datetime import datetime
import time


app = FastAPI(title="My Library API", version="1.0.0")
app.include_router(books_router, prefix="/books", tags=["Books"])
app.include_router(books_router)
fake_books = []


@app.get("/")
async def read_root():
    return {"message": "Welcome to the Library API!"}


@app.post("/books/", response_model=BookResponse)
async def create_book(book: BookCreate):
    new_id = len(fake_books) + 1
    book_obj = BookResponse(id=new_id, created_date=datetime.now(), **book.dict())
    fake_books.append(book_obj)
    return book_obj


