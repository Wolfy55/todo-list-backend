"""Acesso aos dados de usuário."""
from app.models import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Acesso aos dados de usuário."""

    @property
    def model(self) -> type[User]:
        return User

    def get_by_email(self, email: str) -> User | None:
        return (
            self._session.query(User)
            .filter(User.email == User.normalize_email(email))
            .first()
        )

    def email_exists(self, email: str) -> bool:
        return self.get_by_email(email) is not None
