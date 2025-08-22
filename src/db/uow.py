from __future__ import annotations

from typing import TypeVar, Type, TYPE_CHECKING

from db import AsyncSessionMaker

if TYPE_CHECKING:
    from collections.abc import AsyncIterator
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, AsyncSessionTransaction

R = TypeVar("R")


class AsyncUnitOfWork:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self._session_factory = session_factory
        self.session: AsyncSession | None = None
        self.transaction: AsyncSessionTransaction | None = None

    async def __aenter__(self) -> "AsyncUnitOfWork":
        self.session = self._session_factory()
        self.transaction = await self.session.begin()
        return self

    async def __aexit__(self, exc_type, exc, tb):
        try:
            if exc:
                await self.rollback()
            else:
                await self.commit()
        finally:
            if self.session:
                await self.session.close()

    async def commit(self) -> None:
        if self.transaction and not self.transaction.is_active:
            return
        if self.transaction:
            await self.transaction.commit()

    async def rollback(self) -> None:
        if self.transaction and self.transaction.is_active:
            await self.transaction.rollback()

    def repo(self, repo_cls: Type[R]) -> R:
        assert self.session is not None, "UoW session is not initialized"
        return repo_cls(self.session)


async def get_uow() -> AsyncIterator[AsyncUnitOfWork]:
    async with AsyncUnitOfWork(AsyncSessionMaker) as uow:
        yield uow