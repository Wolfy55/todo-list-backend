
"""Password recovery: request an email link and reset the password."""

from __future__ import annotations

from html import escape

from app.core.email import EmailSender
from app.core.exceptions import InvalidPasswordResetToken
from app.core.security import PasswordHasher
from app.models import PasswordResetToken
from app.repositories import PasswordResetTokenRepository, UserRepository


class PasswordService:
    """Two-step password recovery: request the link and reset the password."""

    def __init__(
        self,
        users: UserRepository,
        tokens: PasswordResetTokenRepository,
        hasher: PasswordHasher,
        email_sender: EmailSender,
        frontend_url: str,
        validity_minutes: int,
    ) -> None:
        self._users = users
        self._tokens = tokens
        self._hasher = hasher
        self._email_sender = email_sender
        self._frontend_url = frontend_url
        self._validity_minutes = validity_minutes

    def request_reset(self, email: str) -> None:
        """Generate a single-use link and send it to the account email.

        If the email is not registered, do nothing. The response remains
        the same to avoid revealing which email addresses have accounts.
        """
        user = self._users.get_by_email(email)

        if user is None:
            return

        record, token = PasswordResetToken.generate(
            user.id,
            self._validity_minutes,
        )

        self._tokens.save(record)

        link = f"{self._frontend_url}/redefinir-senha?token={token}"

        self._email_sender.send(
            user.email,
            "Redefinição de senha — ToDo List",
            self._build_html(user.name, link),
        )

    def reset_password(self, token: str, new_password: str) -> None:
        """Reset the owner's password and invalidate the token."""
        record = self._tokens.find_by_token(token)

        if record is None or not record.is_valid():
            raise InvalidPasswordResetToken()

        record.user.set_password(new_password, self._hasher)
        record.mark_as_used()

        # A single commit saves both the new password and the used token.
        self._tokens.save(record)

    def _build_html(self, name: str, link: str) -> str:
        """Build the email body, escaping user-provided content."""
        return (
            f"<p>Olá, {escape(name)}!</p>"
            "<p>"
            "Recebemos um pedido para redefinir a senha da sua conta "
            "no ToDo List."
            "</p>"
            f'<p><a href="{escape(link, quote=True)}">'
            "Criar uma nova senha"
            "</a></p>"
            f"<p>O link vale por {self._validity_minutes} minutos "
            "e funciona uma vez só. "
            "Se não foi você que pediu, ignore este e-mail: "
            "sua senha continua a mesma.</p>"
        )
