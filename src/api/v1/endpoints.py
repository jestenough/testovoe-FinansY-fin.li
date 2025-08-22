from __future__ import annotations

from typing import Annotated, TYPE_CHECKING

from fastapi import APIRouter, Depends, HTTPException, Path, Request

from repositories import URLRepository
from api.dependencies import get_url_repo, get_shortlinks_service
from .schemas import ShortenIn, ShortenOut, StatsOut

from utils.urls import validate_http_url, HTTP_URL

if TYPE_CHECKING:
    from pydantic import HttpUrl
    from utils.short_link import ShortLinkService
    from db.models import URLMap

api = APIRouter(tags=["URL"])

@api.post("/shorten", summary="Сократить ссылку")
async def shorten(
    payload: ShortenIn,
    request: Request,
    repo: URLRepository = Depends(get_url_repo),
    shortlinks: ShortLinkService = Depends(get_shortlinks_service),
) -> str:
    http_url = validate_http_url(payload.url)

    try:
        item: URLMap = await repo.create_with_unique_code(original_url=str(http_url), code_len=6)
    except RuntimeError:
        raise HTTPException(status_code=500, detail="Failed to generate unique code")

    short_url_str = shortlinks.make(code=item.code, request=request)
    short_url = HTTP_URL.validate_python(short_url_str)
    _ = ShortenOut(code=item.code, short_url=short_url)
    return short_url_str


@api.get("/stats/{code}", response_model=StatsOut, summary="Статистика по коду")
async def stats(
    code: Annotated[str, Path(pattern=r"^[A-Za-z0-9]{6}$")],
    repo: URLRepository = Depends(get_url_repo),
) -> StatsOut:
    item = await repo.get_by_code(code)
    if not item:
        raise HTTPException(status_code=404, detail="Code not found")

    http_url: HttpUrl = HTTP_URL.validate_python(item.original_url)
    return StatsOut(
        original_url=http_url,
        clicks=item.clicks,
        created_at=item.created_at,
    )
