# app/redirects.py
from __future__ import annotations

from typing import Annotated, TYPE_CHECKING

from fastapi import APIRouter, Depends, HTTPException, Path
from fastapi.responses import RedirectResponse

from api.dependencies import get_url_repo
from repositories import URLRepository

if TYPE_CHECKING:
    from db.models import URLMap

redirect_api = APIRouter(tags=["Redirect"])

@redirect_api.get(
    "/s/{code}",
    name="redirect_code",
    summary="Редирект по короткому коду (/s/{code})",
    responses={
        307: {"description": "Temporary Redirect"},
        404: {"description": "Not found"}
    },
)
async def redirect_code_with_prefix(
    code: Annotated[str, Path(pattern=r"^[A-Za-z0-9]{6}$")],
    repo: URLRepository = Depends(get_url_repo),
):
    item: URLMap | None = await repo.increment_clicks_and_get(code)
    if not item:
        raise HTTPException(status_code=404, detail="Code not found")

    if "\r" in item.original_url or "\n" in item.original_url:
        raise HTTPException(status_code=400, detail="Invalid URL format")

    return RedirectResponse(url=item.original_url, status_code=307)
