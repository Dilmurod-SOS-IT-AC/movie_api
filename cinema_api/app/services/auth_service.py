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
            raise ConflictError("Email akready registered")

        user = User(
            email = email,
            full_name = data.full_name,
            hashed_password = hash_password(data.password)
        )
        return self.users.add(user)

    def login(self, email: str, password: str) -> str:
        user = self.users.get_by_email(email.lower())

        if user is None or not verify_password(password, user.hashed_password):
            raise AuthError("Wromg email or password")
        if not user.is_active:
            raise AuthError("Account is blocked")
        return create_access_token(user.id)