"""ООП: один базовый класс с общим CRUD для всех таблиц.

Наследник указывает только model = ... и получает get/list/add/update/delete.
Свои особые запросы наследник добавляет как новые методы.
"""

from typing import Any, Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    model: type[ModelT]

    def __init__(self, db: Session):
        self.db = db

    def get(self, obj_id: int) -> ModelT | None:
        return self.db.get(self.model, obj_id)

    def list(self, skip: int = 0, limit: int = 100) -> list[ModelT]:
        stmt = select(self.model).order_by(self.model.id).offset(skip).limit(limit)
        return list(self.db.scalars(stmt))

    def _commit(self) -> None:
        # after a failed commit the session is unusable until rollback
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise

    def add(self, obj: ModelT) -> ModelT:
        self.db.add(obj)
        self._commit()
        self.db.refresh(obj)
        return obj

    def update(self, obj: ModelT, changes: dict[str, Any]) -> ModelT:
        for field, value in changes.items():
            setattr(obj, field, value)
        self._commit()
        self.db.refresh(obj)
        return obj

    def delete(self, obj: ModelT) -> None:
        self.db.delete(obj)
        self._commit()
