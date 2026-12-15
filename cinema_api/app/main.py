from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers import movies, screenings, tickets, auth
from app.exceptions import register_exception_handlers

app = FastAPI(
    title="Кинотеатр API",
    description="Фильмы, сеансы и билеты. JWT, роли, Alembic, сервисный слой.",
    version="1.0.0",
)

register_exception_handlers(app)

app.include_router(auth.router)
app.include_router(movies.router)
app.include_router(screenings.router)
app.include_router(tickets.router)


@app.get("/", tags=["Служебное"], summary="Проверка сервера")
def root():
    return {"message": "Кинотеатр API работает. Документация: /docs"}


@app.get("/health", tags=["Служебное"], summary="Проверка подключения к БД")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"database": "ok"}
