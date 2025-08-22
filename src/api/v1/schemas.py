from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime

class ShortenIn(BaseModel):
    url: str = Field(..., description="Оригинальный URL для сокращения")

class ShortenOut(BaseModel):
    code: str = Field(..., pattern=r"^[A-Za-z0-9]{6}$")
    short_url: HttpUrl

class StatsOut(BaseModel):
    original_url: HttpUrl
    clicks: int
    created_at: datetime
