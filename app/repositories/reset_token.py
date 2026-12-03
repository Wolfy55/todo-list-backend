
"""Repository for password reset tokens."""

from app.models import PasswordResetToken
from app.repositories.base import BaseRepository


class PasswordResetTokenRepository(BaseRepository[PasswordResetToken]):

    @property
    def model(self) -> type[PasswordResetToken]:
        return PasswordResetToken

    def find_by_token(self, token: str) -> PasswordResetToken | None:
        token_hash = PasswordResetToken.calculate_hash(token)

        return (
            self._session.query(PasswordResetToken)
            .filter(PasswordResetToken.token_hash == token_hash)
            .first()
        )
