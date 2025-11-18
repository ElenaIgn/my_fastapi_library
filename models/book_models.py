from pydantic import BaseModel, Field, validator
from typing import Optional
from enum import Enum
from datetime import datetime


class BookStatus(str, Enum):
    AVAILABLE = "свободна"
    BORROWED = "взята"
    RESERVED = "зарезервирована"


class BookGenre(str, Enum):
    FICTION = "сказка"
    NON_FICTION = "нон-факшн"
    FANTASY = "фантастика"
    SCIENCE_FICTION = "наука"
    MYSTERY = "мистика"
    BIOGRAPHY = "биография"
    DRAMA = "драма"
    OTHER = "другое"


class BookCreate(BaseModel):
    title: str = Field(
        ...,
        min_length=1,
        max_length=100,
        example="The Lord of the Rings"
    )

    author: str = Field(
        ...,
        min_length=1,
        max_length=50,
        example="J.R.R. Tolkien"
    )

    year: int = Field(
        ...,
        ge=1000,
        le=2030,
        example=1954
    )

    isbn: Optional[str] = Field(
        None,
        min_length=10,
        max_length=13,
        example="9780544003415",
        description="длинна ISBN должна быть от 10 до 13 символов"
    )

    genre: BookGenre = Field(
        default=BookGenre.FICTION,
        example="фантастика"
    )

    pages: int = Field(
        ...,
        gt=0,
        example=350,
        description="Количество страниц должно быть > 0"
    )

    status: BookStatus = Field(
        default=BookStatus.AVAILABLE,
        example="свободна"
    )

    @validator("isbn")
    def validate_isbn(cls, v):
        if v is not None and not v.isdigit():
            raise ValueError("ISBN содержит только цыфры")
        if v is not None and len(v) not in (10, 13):
            raise ValueError("длинна ISBN должна быть от 10 до 13 символов")
        return v

    @validator("year")
    def validate_year(cls, v):
        current_year = datetime.now().year
        if v > current_year:
            raise ValueError("Год выпуска книги не может быть позже текущего")
        return v


class Book(BookCreate):
    id: int = Field(..., example=1)



class BookResponse(Book):
    created_date: datetime = Field(
        default_factory=datetime.now,
        example=str(datetime.now())
    )

    

