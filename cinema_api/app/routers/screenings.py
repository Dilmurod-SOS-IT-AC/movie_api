from datetime import date

from fastapi import APIRouter, Depends, Path, Query, status

from app.dependencies import get_screening_service, require_admin
from app.schemas import MAX_INT, ScreeningCreate, ScreeningRead, SeatsInfo
from app.services.movie_service import ScreeningService

router = APIRouter(prefix="/screenings", tags=["Сеансы"])


@router.get("/", response_model=list[ScreeningRead], summary="Расписание сеансов")
def list_screenings(movie_id: int | None = Query(default=None, gt=0, le=MAX_INT),
                    on_date: date | None = Query(default=None, description="ГГГГ-ММ-ДД"),
                    service: ScreeningService = Depends(get_screening_service)):
    return service.search(movie_id, on_date)


@router.get("/{screening_id}", response_model=ScreeningRead, summary="Сеанс по id")
def get_screening(screening_id: int = Path(gt=0, le=MAX_INT),
                  service: ScreeningService = Depends(get_screening_service)):
    return service.get(screening_id)


@router.get("/{screening_id}/seats", response_model=SeatsInfo, summary="Свободные места")
def get_seats(screening_id: int = Path(gt=0, le=MAX_INT),
              service: ScreeningService = Depends(get_screening_service)):
    return service.seats(screening_id)


@router.post("/", response_model=ScreeningRead, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_admin)], summary="Добавить сеанс (админ)")
def create_screening(data: ScreeningCreate,
                     service: ScreeningService = Depends(get_screening_service)):
    return service.create(data)


@router.delete("/{screening_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_admin)], summary="Удалить сеанс (админ)")
def delete_screening(screening_id: int = Path(gt=0, le=MAX_INT),
                     service: ScreeningService = Depends(get_screening_service)):
    service.delete(screening_id)
