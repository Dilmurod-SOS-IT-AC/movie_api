from datetime import timedelta

from app.clock import now_local

MOVIE = {"title": "Интерстеллар", "duration_minutes": 169, "age_rating": "12+"}


def test_page_and_health(client):
    assert "Кинотеатр" in client.get("/").text
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/health").json() == {"database": "ok"}


def test_admin_manages_movies(client, admin_headers):
    movie = client.post("/movies/", json=MOVIE, headers=admin_headers).json()
    url = f"/movies/{movie['id']}"
    changed = client.patch(url, json={"title": "Новое имя"}, headers=admin_headers).json()
    assert (changed["title"], changed["duration_minutes"]) == ("Новое имя", 169)
    assert client.delete(url, headers=admin_headers).status_code == 204
    assert client.get(url).status_code == 404


def test_only_admin_can_change(client, user_headers):
    assert client.post("/movies/", json=MOVIE, headers=user_headers).status_code == 403
    assert client.post("/movies/", json=MOVIE).status_code == 401


def test_null_and_huge_values_are_rejected(client, admin_headers, screening):
    assert client.patch("/movies/1", json={"title": None}, headers=admin_headers).status_code == 422
    assert client.get("/movies/99999999999").status_code == 422


def test_movie_with_screenings_is_not_deleted(client, admin_headers, screening):
    assert client.delete(f"/movies/{screening.movie_id}", headers=admin_headers).status_code == 409


def test_search_by_date(client, screening):
    day = screening.start_time.date()
    assert len(client.get("/screenings/", params={"on_date": day}).json()) == 1
    assert client.get("/screenings/", params={"on_date": day + timedelta(days=1)}).json() == []
    assert client.get("/screenings/", params={"on_date": "9999-12-31"}).json() == []


def test_screening_time_is_cinema_time(client, admin_headers, screening):
    data = {"movie_id": screening.movie_id, "hall": "1", "price": 1, "total_seats": 5}
    for sent, stored in (("2030-01-01T14:00:00Z", "2030-01-01T19:00:00"),
                         ("2030-01-01T19:00:00", "2030-01-01T19:00:00")):
        response = client.post("/screenings/", json=data | {"start_time": sent}, headers=admin_headers)
        assert response.json()["start_time"] == stored
    assert now_local().tzinfo is None
