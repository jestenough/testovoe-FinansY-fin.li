from __future__ import annotations

from typing import Optional

from fastapi import HTTPException
from pydantic import HttpUrl, TypeAdapter, ValidationError

__all__ = (
    "HTTP_URL",
    "parse_http_url",
    "validate_http_url",
    "normalize_url_str",
    "try_parse_http_url",
)

HTTP_URL = TypeAdapter(HttpUrl)


def parse_http_url(value: str) -> HttpUrl:
    return HTTP_URL.validate_python((value or "").strip())


def validate_http_url(value: str) -> HttpUrl:
    try:
        return parse_http_url(value)
    except ValidationError:
        raise HTTPException(status_code=400, detail="Invalid URL format")


def normalize_url_str(value: str) -> str:
    return str(parse_http_url(value))


def try_parse_http_url(value: str) -> Optional[HttpUrl]:
    try:
        return parse_http_url(value)
    except ValidationError:
        return None
