"""Persistent binary image backup stored in PostgreSQL for ephemeral-disk deployments."""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import DateTime, LargeBinary, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class StoredImage(Base):
    """Durable copy of uploaded raster images so Render ephemeral disks never lose uploads."""

    __tablename__ = "stored_images"

    filename: Mapped[str] = mapped_column(String(120), primary_key=True)
    media_type: Mapped[str] = mapped_column(String(40), nullable=False, default="image/png")
    content: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=text("now()"),
    )
