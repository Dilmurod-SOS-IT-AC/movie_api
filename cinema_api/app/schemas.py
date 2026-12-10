from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models import Role

# ---------- users and tokens ----------

class UserCreate(BaseModel):
    email: str = Field(pattern=r"^[\w.+-]+@[\w-]+\.[\w.-]+$", examples=["ali@mail.uz"])
    full_name: str = Field(min_length=2, max_length=100, examples=["Ali Valiev"])
    password: str = Field(min_length=8, max_length=100, examples=["secret123"])


class UserRead(BaseModel):
    id: int
    email: str
    full_name: str
    role: Role
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- movies ----------

class MovieCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200, examples=["Интерстеллар"])
    description: str = Field(default="", max_length=1000)
    duration_minutes: int = Field(gt=0, le=600, examples=[169])
    age_rating: str = Field(default="0+", pattern=r"^(0|6|12|16|18)\+$", examples=["12+"])


class MovieUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    duration_minutes: int | None = Field(default=None, gt=0, le=600)
    age_rating: str | None = Field(default=None, pattern=r"^(0|6|12|16|18)\+$")


class MovieRead(MovieCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


# ---------- screenings ----------

class ScreeningCreate(BaseModel):
    movie_id: int = Field(gt=0, examples=[1])
    hall: str = Field(min_length=1, max_length=50, examples=["Зал 1"])
    start_time: datetime = Field(examples=["2026-12-20T19:00:00"])
    price: int = Field(gt=0, examples=[50000])
    total_seats: int = Field(gt=0, le=500, examples=[40])


class ScreeningRead(BaseModel):
    id: int
    movie_id: int
    hall: str
    start_time: datetime
    price: int
    total_seats: int
    movie: MovieRead

    model_config = ConfigDict(from_attributes=True)


class SeatsInfo(BaseModel):
    screening_id: int
    total_seats: int
    free_seats: list[int]


# ---------- tickets ----------

class TicketCreate(BaseModel):
    screening_id: int = Field(gt=0, examples=[1])
    seat_number: int = Field(gt=0, examples=[7])


class TicketRead(BaseModel):
    id: int
    screening_id: int
    seat_number: int
    price: int
    created_at: datetime
    screening: ScreeningRead

    model_config = ConfigDict(from_attributes=True)
