from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestFormStrict

from app.dependencies import get_auth_service, get_current_user
from app.models import User
from app.schemas import Token, UserCreate, UserRead
from app.services.auth_service import AuthService

router = APIRouter(prefix='/auth', tags=["auth"])

@router.post("/register", response_model=UserRead, status_code=201)
def register(data: UserCreate, service: AuthService = Depends(get_auth_service)):
    return service.register(data)


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestFormStrict = Depends(), service: AuthService = Depends(get_auth_service)):
    return Token(access_token=service.login(form.username, form.password))

@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)): return user
