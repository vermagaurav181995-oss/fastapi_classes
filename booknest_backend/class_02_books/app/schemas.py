from datetime import date, datetime, timezone
from typing import Annotated, Generic, Literal, TypeVar

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator


def as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


UTCDateTime = Annotated[datetime, AfterValidator(as_utc)]
FullName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Password = Annotated[str, StringConstraints(min_length=8, max_length=128)]
LowerEmail = Annotated[EmailStr, AfterValidator(str.lower)]

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Author = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Genre = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
Description = Annotated[str, StringConstraints(strip_whitespace=True, max_length=2000)]
Price = Annotated[float, Field(gt=0), AfterValidator(lambda v: round(v, 2))]
Stock = Annotated[int, Field(ge=0)]
Year = Annotated[int, Field(ge=1000)]

BookSort = Literal["title", "-title", "price", "-price", "rating", "-rating", "published_year", "-published_year"]

T = TypeVar("T")


class UserCreate(BaseModel):
    full_name: FullName
    email: LowerEmail
    password: Password


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    role: Literal["user", "admin"]
    created_at: UTCDateTime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


def not_in_future(year: int | None) -> int | None:
    if year is not None and year > date.today().year:
        raise ValueError(f"Input should be less than or equal to {date.today().year}")
    return year


class BookCreate(BaseModel):
    title: Title
    author: Author
    genre: Genre
    description: Description = ""
    price: Price
    stock: Stock
    published_year: Year

    _year = field_validator("published_year")(not_in_future)


class BookUpdate(BaseModel):
    title: Title | None = None
    author: Author | None = None
    genre: Genre | None = None
    description: Description | None = None
    price: Price | None = None
    stock: Stock | None = None
    published_year: Year | None = None

    _year = field_validator("published_year")(not_in_future)


class BookOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    genre: str
    description: str
    price: float
    stock: int
    published_year: int
    avg_rating: float = 0
    review_count: int = 0


class BookFilters(BaseModel):
    search: str | None = None
    genre: str | None = None
    in_stock: bool | None = None
    sort: BookSort = "title"
    page: int = Field(1, ge=1)
    size: int = Field(8, ge=1, le=50)


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int
    pages: int
