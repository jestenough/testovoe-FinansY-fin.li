from __future__ import annotations

from typing import TYPE_CHECKING

from fastapi import Depends

from core.config import settings
from db.uow import get_uow
from repositories import URLRepository
from utils.short_link import ShortLinkService

if TYPE_CHECKING:
    from db.uow import AsyncUnitOfWork


def get_shortlinks_service() -> ShortLinkService:
    return ShortLinkService(force_https=settings.FORCE_HTTPS)

def get_url_repo(uow: AsyncUnitOfWork = Depends(get_uow)) -> URLRepository:
    return uow.repo(URLRepository)
