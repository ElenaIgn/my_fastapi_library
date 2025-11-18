from fastapi import APIRouter
from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Optional
from datetime import datetime

from models.book_models import Book, BookCreate, BookResponse
from database import books_db, current_id

router = APIRouter()

@router.get("/")
def get_books():
    return {"message": "Работа с библиотекой"}


router = APIRouter(prefix="/books", tags=["Books"])



@router.get("/", response_model=List[Book])
def get_all_books(
    skip: int = Query(0, ge=0, description="Количество для пропуска"),
    limit: int = Query(10, ge=1, le=100, description="Максимальное количество книг для возврата"),
    sort_by: Optional[str] = Query(
        None,
        enum=["title", "year"],
        description="Сортировка книг по году и названию",
    )
):
    result = books_db.copy()

    # сортировка
    if sort_by:
        result.sort(key=lambda book: getattr(book, sort_by))

    # пагинация
    return result[skip: skip + limit]



@router.get("/search", response_model=List[Book])
def search_books(
    author: Optional[str] = None,
    title: Optional[str] = None,
):
    result = books_db

    if author:
        result = [b for b in result if author.lower() in b.author.lower()]

    if title:
        result = [b for b in result if title.lower() in b.title.lower()]

    return result


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(book_data: BookCreate):
    global current_id

    # Проверка уникальности ISBN
    if book_data.isbn:
        for book in books_db:
            if book.isbn == book_data.isbn:
                raise HTTPException(
                    status_code=409,
                    detail="Книга с таким ISBN уже есть"
                )

    new_book = BookResponse(
        id=current_id,
        created_date=datetime.now(),
        version=1,
        **book_data.dict()
    )
    books_db.append(new_book)
    current_id += 1

    return new_book



@router.put("/{book_id}", response_model=BookResponse)
def update_book(book_id: int, updated_data: BookCreate, version: int = Query(...)):
    for idx, book in enumerate(books_db):

        if book.id == book_id:

            # Оптимистичная блокировка
            if book.version != version:
                raise HTTPException(
                    status_code=409,
                    detail=f"Книга была обновлена. Текущая версия книги: {book.version}"
                )

            # Проверка уникальности ISBN при обновлении
            if updated_data.isbn:
                for other_book in books_db:
                    if other_book.id != book_id and other_book.isbn == updated_data.isbn:
                        raise HTTPException(
                            status_code=409,
                            detail="Книга с таким ISBN уже есть"
                        )

            # Обновление
            updated_book = BookResponse(
                id=book_id,
                created_date=book.created_date,
                version=book.version + 1,  
                **updated_data.dict()
            )

            books_db[idx] = updated_book
            return updated_book

    raise HTTPException(status_code=404, detail="Книга не найдена")



@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int):
    for idx, book in enumerate(books_db):
        if book.id == book_id:
            books_db.pop(idx)
            return

    raise HTTPException(status_code=404, detail="Книга не найдена")


from fastapi import Query

