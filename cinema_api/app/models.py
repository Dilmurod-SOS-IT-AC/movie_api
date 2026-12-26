from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Role(str, Enum):
    user = "user"
    admin = "admin"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(100))
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default=Role.user.value)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    tickets: Mapped[list["Ticket"]] = relationship(back_populates="user")


class Movie(Base):
    __tablename__ = "movies"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(String(1000), default="")
    duration_minutes: Mapped[int]
    age_rating: Mapped[str] = mapped_column(String(5), server_default="0+")

    screenings: Mapped[list["Screening"]] = relationship(back_populates="movie")


class Screening(Base):
    # not "session": that name is taken by sqlalchemy
    __tablename__ = "screenings"

    id: Mapped[int] = mapped_column(primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"))
    hall: Mapped[str] = mapped_column(String(50))
    start_time: Mapped[datetime] = mapped_column(DateTime)
    price: Mapped[int]          # price in uzs
    total_seats: Mapped[int]

    movie: Mapped["Movie"] = relationship(back_populates="screenings", lazy="joined")
    tickets: Mapped[list["Ticket"]] = relationship(
        back_populates="screening", cascade="all, delete-orphan"
    )


class Ticket(Base):
    __tablename__ = "tickets"
    # one seat can be sold once per screening
    __table_args__ = (UniqueConstraint("screening_id", "seat_number"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    screening_id: Mapped[int] = mapped_column(ForeignKey("screenings.id"))
    seat_number: Mapped[int]
    price: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="tickets")
    # joined: lists load in one query, not one per row
    screening: Mapped["Screening"] = relationship(back_populates="tickets", lazy="joined")
