from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.enums import RoleName
from app.models.user import Role, User


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def ensure_default_roles(self) -> None:
        existing = set(self.db.scalars(select(Role.name)).all())
        for role_name in RoleName:
            if role_name.value not in existing:
                self.db.add(Role(name=role_name.value, description=role_name.name.replace("_", " ").title()))
        self.db.flush()

    def register(self, *, email: str, full_name: str, password: str) -> User:
        self.ensure_default_roles()
        existing_user = self.db.scalar(select(User).where(User.email == email.lower()))
        if existing_user is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email already exists.",
            )

        user_count = self.db.scalar(select(User).limit(1))
        default_role_name = RoleName.ADMINISTRATOR if user_count is None else RoleName.STANDARD_USER
        default_role = self.db.scalar(select(Role).where(Role.name == default_role_name.value))
        if default_role is None:
            raise RuntimeError("Default role was not created.")

        user = User(
            email=email.lower(),
            full_name=full_name.strip(),
            hashed_password=hash_password(password),
            roles=[default_role],
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def authenticate(self, *, email: str, password: str) -> str:
        user = self.db.scalar(select(User).where(User.email == email.lower(), User.is_active.is_(True)))
        if user is None or not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return create_access_token(user.id)
