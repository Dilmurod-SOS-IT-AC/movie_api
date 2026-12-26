from datetime import date

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import ConflictError, NotFoundError
from app.models import Movie, Screening
from app.repositories.repositories import MovieRepository, ScreeningRepository
from app.schemas import MovieCreate, MovieUpdate, ScreeningCreate, SeatsInfo


class MovieService:
    def __init__(self, db: Session):
        self.movies = MovieRepository(db)

    def get(self, movie_id: int) -> Movie:
        movie = self.movies.get(movie_id)
        if movie is None:
            raise NotFoundError(f"Фильм id={movie_id} не найден")
        return movie

    def list(self, skip: int, limit: int) -> list[Movie]:
        return self.movies.list(skip, limit)

    def create(self, data: MovieCreate) -> Movie:
        return self.movies.add(Movie(**data.model_dump()))

    def update(self, movie_id: int, data: MovieUpdate) -> Movie:
        return self.movies.update(self.get(movie_id), data.model_dump(exclude_unset=True))

    def delete(self, movie_id: int) -> None:
        movie = self.get(movie_id)
        if self.movies.has_screenings(movie_id):
            raise ConflictError("Нельзя удалить: у фильма есть сеансы")
        try:
            self.movies.delete(movie)
        except IntegrityError:
            # a screening was added between the check and the delete
            raise ConflictError("Нельзя удалить: у фильма есть сеансы")


class ScreeningService:
    def __init__(self, db: Session):
        self.screenings = ScreeningRepository(db)
        self.movie_service = MovieService(db)

    def get(self, screening_id: int) -> Screening:
        screening = self.screenings.get(screening_id)
        if screening is None:
            raise NotFoundError(f"Сеанс id={screening_id} не найден")
        return screening

    def search(self, movie_id: int | None, on_date: date | None) -> list[Screening]:
        return self.screenings.search(movie_id, on_date)

    def create(self, data: ScreeningCreate) -> Screening:
        self.movie_service.get(data.movie_id)  # 404, если фильма нет
        return self.screenings.add(Screening(**data.model_dump()))

    def delete(self, screening_id: int) -> None:
        self.screenings.delete(self.get(screening_id))

    def seats(self, screening_id: int) -> SeatsInfo:
        screening = self.get(screening_id)
        taken = self.screenings.taken_seats(screening_id)
        free = [n for n in range(1, screening.total_seats + 1) if n not in taken]
        return SeatsInfo(screening_id=screening_id,
                         total_seats=screening.total_seats,
                         free_seats=free)
