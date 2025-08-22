from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from core.config import settings

engine = create_async_engine(
    settings.database_uri,
    echo=settings.DB_ECHO,
    pool_size=settings.DB_POOL_SIZE
)

AsyncSessionMaker = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
