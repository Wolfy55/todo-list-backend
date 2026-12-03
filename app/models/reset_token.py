
"""Password reset token entity."""

from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from app.core.dates import now_utc, to_utc
from app.db.database import Base


class PasswordResetToken(Base):
    """Password reset token with limited validity and single use."""

    __tablename__ = "tokens_redefinicao"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    token_hash = Column(String(64), nullable=False, unique=True, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=now_utc)

    user = relationship("User")

    @staticmethod
    def calculate_hash(token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    @classmethod
    def generate(
        cls,
        user_id: int,
        validity_minutes: int,
    ) -> tuple[PasswordResetToken, str]:
        token = secrets.token_urlsafe(32)

        record = cls(
            user_id=user_id,
            token_hash=cls.calculate_hash(token),
            expires_at=now_utc() + timedelta(minutes=validity_minutes),
        )

        return record, token

    def is_valid(self, now: datetime | None = None) -> bool:
        return (
            self.used_at is None
            and (now or now_utc()) < to_utc(self.expires_at)
        )

    def mark_as_used(self) -> None:
        self.used_at = now_utc()
