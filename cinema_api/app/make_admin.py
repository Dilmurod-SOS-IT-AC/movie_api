"""Make a registered user an admin: python -m app.make_admin admin@cinema.uz"""

import sys

from app.database import SessionLocal
from app.models import Role
from app.repositories.repositories import UserRepository


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m app.make_admin EMAIL")
    email = sys.argv[1].lower()
    with SessionLocal() as db:
        users = UserRepository(db)
        user = users.get_by_email(email)
        if user is None:
            sys.exit(f"{email} is not registered. Register on the site first.")
        users.update(user, {"role": Role.admin.value})
    print(f"{email} is now an admin")


if __name__ == "__main__":
    main()
