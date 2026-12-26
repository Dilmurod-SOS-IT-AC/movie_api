from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import AuthError, ConflictError
from app.models import User
from app.repositories.repositories import UserRepository
from app.schemas import UserCreate
from app.security import create_access_token, hash_password, verify_password

class AuthService:
    def __init__(self, db: Session):
        self.users = UserRepository(db)

    def register(self, data: UserCreate) -> User:
        email = data.email.lower()
        if self.users.get_by_email(email):
            raise ConflictError("Эта почта уже зарегистрирована")

        user = User(
            email = email,
            full_name = data.full_name,
            hashed_password = hash_password(data.password)
        )
        try:
            return self.users.add(user)
        except IntegrityError:
            # same email registered twice at the same moment
            raise ConflictError("Эта почта уже зарегистрирована")

    def login(self, email: str, password: str) -> str:
        user = self.users.get_by_email(email.lower())

        if user is None or not verify_password(password, user.hashed_password):
            raise AuthError("Неверная почта или пароль")
        if not user.is_active:
            raise AuthError("Аккаунт заблокирован")
        return create_access_token(user.id)
