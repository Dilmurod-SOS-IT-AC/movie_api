from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.clock import now_local
from app.exceptions import (BadRequestError, NotFoundError, PermissionDeniedError,
                            ScreeningStartedError, SeatTakenError)
from app.models import Role, Ticket, User
from app.repositories.repositories import ScreeningRepository, TicketRepository
from app.schemas import TicketCreate
from app.services.movie_service import ScreeningService


class TicketService:
    """Вся логика покупки билетов — здесь, а не в роутере."""

    def __init__(self, db: Session):
        self.tickets = TicketRepository(db)
        self.screenings = ScreeningRepository(db)
        self.screening_service = ScreeningService(db)

    def buy(self, user: User, data: TicketCreate) -> Ticket:
        screening = self.screening_service.get(data.screening_id)

        if screening.start_time <= now_local():
            raise ScreeningStartedError()
        if data.seat_number > screening.total_seats:
            raise BadRequestError(f"В зале только {screening.total_seats} мест")
        if data.seat_number in self.screenings.taken_seats(screening.id):
            raise SeatTakenError(data.seat_number)

        ticket = Ticket(
            user_id=user.id,
            screening_id=screening.id,
            seat_number=data.seat_number,
            price=screening.price,
        )
        try:
            return self.tickets.add(ticket)
        except IntegrityError:
            # two buyers at the same moment: the unique constraint lets only one through
            raise SeatTakenError(data.seat_number)

    def my_tickets(self, user: User) -> list[Ticket]:
        return self.tickets.list_by_user(user.id)

    def for_screening(self, screening_id: int) -> list[Ticket]:
        self.screening_service.get(screening_id)
        return self.tickets.list_by_screening(screening_id)

    def cancel(self, user: User, ticket_id: int) -> None:
        ticket = self.tickets.get(ticket_id)
        if ticket is None:
            raise NotFoundError(f"Билет id={ticket_id} не найден")
        if ticket.user_id != user.id and user.role != Role.admin.value:
            raise PermissionDeniedError("Это не ваш билет")
        if ticket.screening.start_time <= now_local():
            raise ScreeningStartedError()
        self.tickets.delete(ticket)
