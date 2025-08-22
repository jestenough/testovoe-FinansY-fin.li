from datetime import datetime

from sqlalchemy import String, Integer, DateTime, func, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column

from .base import BaseModel

__all__ = ("URLMap", )

class URLMap(BaseModel):
    __tablename__ = "url_map"
    __table_args__ = (
        UniqueConstraint("code", name="uq_url_map_code"),
        Index("ix_url_map_code", "code"),
        Index("ix_url_map_created_at", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(6), nullable=False)
    original_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    clicks: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
