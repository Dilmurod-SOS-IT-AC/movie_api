from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.exceptions import AuthError, PermissionDeniedError
from app.models import Role, User
from app.security import decode_access_token
from app.services.auth_service import AuthService
from app.services.movie_service import MovieService, ScreeningService
from app.services.ticket_service import TicketService



oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    user_id = decode_access_token(token)
    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise AuthError("Пользователь не найден")
    return user

def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != Role.admin.value:
        raise PermissionDeniedError("Доступно только администратору")
    return user



def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db)

def get_movie_service(db: Session = Depends(get_db)) -> MovieService:
    return MovieService(db)

def get_screening_service(db: Session = Depends(get_db)) -> ScreeningService:
    return ScreeningService(db)

def get_ticket_service(db: Session = Depends(get_db)) -> TicketService:
    return TicketService(db)

