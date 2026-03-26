from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def create_engine(pg_url: str, pg_echo: bool = False) -> AsyncEngine:
    async_engine = create_async_engine(url=pg_url, echo=pg_echo)
    return async_engine


def create_pool(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    async_session = async_sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)
    return async_session
