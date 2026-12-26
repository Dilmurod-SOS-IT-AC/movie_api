import pytest

from app.exceptions import SeatTakenError
from app.models import Ticket, User
from app.schemas import TicketCreate
from app.services.ticket_service import TicketService


def buy(client, headers, screening_id, seat=1):
    return client.post("/tickets/", json={"screening_id": screening_id, "seat_number": seat}, headers=headers)


def test_buy_and_return(client, user_headers, screening):
    ticket = buy(client, user_headers, screening.id, 7)
    assert ticket.status_code == 201
    assert ticket.json()["price"] == 50000
    seats = f"/screenings/{screening.id}/seats"
    assert 7 not in client.get(seats).json()["free_seats"]
    assert len(client.get("/tickets/me", headers=user_headers).json()) == 1

    assert client.delete(f"/tickets/{ticket.json()['id']}", headers=user_headers).status_code == 204
    assert 7 in client.get(seats).json()["free_seats"]


def test_seat_is_sold_once(client, user_headers, admin_headers, screening):
    assert buy(client, user_headers, screening.id).status_code == 201
    assert buy(client, admin_headers, screening.id).status_code == 409


def test_two_buyers_at_the_same_moment(client, db, user_headers, screening):
    user = db.query(User).first()
    service = TicketService(db)
    # the second buyer checked the seats before the first one paid
    service.screenings.taken_seats = lambda screening_id: set()
    order = TicketCreate(screening_id=screening.id, seat_number=1)
    service.buy(user, order)
    with pytest.raises(SeatTakenError):
        service.buy(user, order)
    assert db.query(Ticket).count() == 1


def test_wrong_seat_past_screening_and_guest(client, user_headers, screening, past_screening):
    assert buy(client, user_headers, screening.id, 26).status_code == 400
    assert buy(client, user_headers, past_screening.id).status_code == 400
    assert buy(client, user_headers, 999).status_code == 404
    assert buy(client, {}, screening.id).status_code == 401


def test_cannot_return_someone_elses_ticket(client, user_headers, admin_headers, screening):
    ticket_id = buy(client, admin_headers, screening.id).json()["id"]
    assert client.delete(f"/tickets/{ticket_id}", headers=user_headers).status_code == 403


def test_only_admin_sees_tickets_of_a_screening(client, user_headers, admin_headers, screening):
    url = f"/tickets/screening/{screening.id}"
    assert client.get(url, headers=user_headers).status_code == 403
    assert client.get(url, headers=admin_headers).status_code == 200
