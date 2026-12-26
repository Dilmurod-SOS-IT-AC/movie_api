from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DBAPIError


class AppError(Exception):
    status_code: int = 400

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class BadRequestError(AppError):
    status_code = 400

class AuthError(AppError):
    status_code = 401

class PermissionDeniedError(AppError):
    status_code = 403

class NotFoundError(AppError):
    status_code = 404

class ConflictError(AppError):
    status_code = 409


class SeatTakenError(ConflictError):
    def __init__(self, seat_number: int):
        super().__init__(f"Место {seat_number} уже занято")

class ScreeningStartedError(BadRequestError):
    def __init__(self):
        super().__init__("Сеанс уже начался")

def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        headers = {"WWW-Authenticate": "Bearer"} if isinstance(exc, AuthError) else None
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
            headers=headers
        )

    @app.exception_handler(DBAPIError)
    async def bad_data_handler(request: Request, exc: DBAPIError):
        # sqlstate 22xxx: postgres cannot store the value (e.g. a zero byte in text)
        info = exc.orig.args[0] if exc.orig and exc.orig.args else None
        if isinstance(info, dict) and str(info.get("C", "")).startswith("22"):
            return JSONResponse(status_code=400, content={"detail": "Некорректные данные"})
        raise exc
