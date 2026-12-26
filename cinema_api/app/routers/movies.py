from fastapi import APIRouter, Depends, Path, Query, status

from app.dependencies import get_movie_service, require_admin
from app.schemas import MAX_INT, MovieCreate, MovieRead, MovieUpdate
from app.services.movie_service import MovieService

router = APIRouter(prefix="/movies", tags=["Фильмы"])


@router.get("/", response_model=list[MovieRead], summary="Список фильмов")
def list_movies(skip: int = Query(default=0, ge=0, le=MAX_INT),
                limit: int = Query(default=20, ge=1, le=100),
                service: MovieService = Depends(get_movie_service)):
    return service.list(skip, limit)


@router.get("/{movie_id}", response_model=MovieRead, summary="Фильм по id")
def get_movie(movie_id: int = Path(gt=0, le=MAX_INT),
              service: MovieService = Depends(get_movie_service)):
    return service.get(movie_id)


# role check without an extra argument
@router.post("/", response_model=MovieRead, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_admin)], summary="Добавить фильм (админ)")
def create_movie(data: MovieCreate, service: MovieService = Depends(get_movie_service)):
    return service.create(data)


@router.patch("/{movie_id}", response_model=MovieRead,
              dependencies=[Depends(require_admin)], summary="Изменить фильм (админ)")
def update_movie(data: MovieUpdate, movie_id: int = Path(gt=0, le=MAX_INT),
                 service: MovieService = Depends(get_movie_service)):
    return service.update(movie_id, data)


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_admin)], summary="Удалить фильм (админ)")
def delete_movie(movie_id: int = Path(gt=0, le=MAX_INT),
                 service: MovieService = Depends(get_movie_service)):
    service.delete(movie_id)
