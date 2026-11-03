"""Acesso aos dados de usuário."""

from __future__ import annotations

from app.models import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Acesso aos dados de usuário."""

    @property
    def model(self) -> type[User]:
        return User

    def get_by_email(self, email: str) -> User | None:
        """Busca pelo e-mail, normalizado como o modelo normaliza ao gravar.

        Sem a normalização, um cadastro feito com `"Ana@Exemplo.com"` não seria
        encontrado por uma busca com `"ana@exemplo.com"`.
        """
        return (
            self._session.query(User)
            .filter(User.email == User.normalize_email(email))
            .first()
        )

    def email_already_exist(self, email: str) -> bool:
        """Informe se já há usuário cadastrado com este e-mail (RN-01)."""
        return self.get_by_email(email) is not None