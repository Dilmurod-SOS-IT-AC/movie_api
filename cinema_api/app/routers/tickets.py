from fastapi import APIRouter, Depends, Path, status

from app.dependencies import get_current_user, get_ticket_service, require_admin
from app.models import User
from app.schemas import MAX_INT, TicketCreate, TicketRead
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/tickets", tags=["Билеты"])


@router.post("/", response_model=TicketRead, status_code=status.HTTP_201_CREATED,
             summary="Купить билет")
def buy_ticket(data: TicketCreate,
               user: User = Depends(get_current_user),
               service: TicketService = Depends(get_ticket_service)):
    return service.buy(user, data)


# fixed path goes above paths with params
@router.get("/me", response_model=list[TicketRead], summary="Мои билеты")
def my_tickets(user: User = Depends(get_current_user),
               service: TicketService = Depends(get_ticket_service)):
    return service.my_tickets(user)


@router.get("/screening/{screening_id}", response_model=list[TicketRead],
            dependencies=[Depends(require_admin)], summary="Билеты сеанса (админ)")
def tickets_for_screening(screening_id: int = Path(gt=0, le=MAX_INT),
                          service: TicketService = Depends(get_ticket_service)):
    return service.for_screening(screening_id)


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT,
               summary="Вернуть билет")
def cancel_ticket(ticket_id: int = Path(gt=0, le=MAX_INT),
                  user: User = Depends(get_current_user),
                  service: TicketService = Depends(get_ticket_service)):
    service.cancel(user, ticket_id)
