from datetime import date, datetime, time, timedelta

from sqlalchemy import select

from app.models import Movie, Screening, Ticket, User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))


class MovieRepository(BaseRepository[Movie]):
    model = Movie

    def has_screenings(self, movie_id: int) -> bool:
        stmt = select(Screening.id).where(Screening.movie_id == movie_id).limit(1)
        return self.db.scalar(stmt) is not None


class ScreeningRepository(BaseRepository[Screening]):
    model = Screening

    def search(self, movie_id: int | None, on_date: date | None) -> list[Screening]:
        stmt = select(Screening).order_by(Screening.start_time)
        if movie_id:
            stmt = stmt.where(Screening.movie_id == movie_id)
        if on_date:
            day_start = datetime.combine(on_date, time.min)
            stmt = stmt.where(Screening.start_time >= day_start,
                              Screening.start_time < day_start + timedelta(days=1))
        return list(self.db.scalars(stmt))

    def taken_seats(self, screening_id: int) -> set[int]:
        stmt = select(Ticket.seat_number).where(Ticket.screening_id == screening_id)
        return set(self.db.scalars(stmt))


class TicketRepository(BaseRepository[Ticket]):
    model = Ticket

    def list_by_user(self, user_id: int) -> list[Ticket]:
        stmt = select(Ticket).where(Ticket.user_id == user_id).order_by(Ticket.id)
        return list(self.db.scalars(stmt))

    def list_by_screening(self, screening_id: int) -> list[Ticket]:
        stmt = (select(Ticket).where(Ticket.screening_id == screening_id)
                .order_by(Ticket.seat_number))
        return list(self.db.scalars(stmt))