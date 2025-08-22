from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import URLMap
from repositories.base import BaseRepository
from utils.codegen import generate_code

__all__ = ("URLRepository",)


class URLRepository(BaseRepository[URLMap]):
    def __init__(self, session: AsyncSession):
        super().__init__(URLMap, session)

    async def get_by_code(self, code: str) -> URLMap | None:
        stmt = select(self.model).where(self.model.code == code)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_with_unique_code(
        self,
        original_url: str,
        code_len: int = 6,
        max_attempts: int = 10,
    ) -> URLMap:
        for _ in range(max_attempts):
            code = generate_code(code_len)
            exists = await self.session.scalar(select(self.model.id).where(self.model.code == code))
            if exists:
                continue

            item: URLMap = URLMap(code=code, original_url=original_url)
            self.session.add(item)
            await self.session.flush()
            await self.session.refresh(item)
            return item

        raise RuntimeError("Failed to generate unique code")

    async def increment_clicks_and_get(self, code: str) -> URLMap | None:
        item: URLMap | None = await self.get_by_code(code)
        if not item:
            return None

        await self.session.execute(
            update(self.model)
            .where(self.model.id == item.id)
            .values(clicks=self.model.clicks + 1)
        )
        await self.session.flush()

        return item
