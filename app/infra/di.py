from typing import AsyncIterable

from dishka import AnyOf, Provider, Scope, from_context, provide
from faststream.redis import RedisBroker
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker
from aiobotocore.session import AioSession, AioBaseClient

from app.application.usecases.completed import CompletedReportUseCase
from app.application.publisher import BasePublisher
from app.application.usecases.create import CreateReportUseCase
from app.application.usecases.failed import FailedReportUseCase
from app.application.usecases.process import ProcessReportUseCase
from app.application.storage import BaseStorage
from app.domain.repository import BaseReportRepository
from app.infra.config import Config
from app.infra.db.connection import create_engine, create_pool
from app.infra.publisher import RedisPublisher
from app.infra.db.repository import SQLAlchemyReportRepository
from app.infra.storage import S3Storage


class AppProvider(Provider):

    config = from_context(Config, scope=Scope.APP)
    broker = from_context(RedisBroker, scope=Scope.APP)

    @provide(scope=Scope.APP)
    async def get_engine(self, config: Config) -> AsyncIterable[AsyncEngine]:
        engine = create_engine(pg_url=config.pg_url)
        yield engine
        await engine.dispose()

    @provide(scope=Scope.APP)
    async def get_pool(self, engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
        return create_pool(engine=engine)

    @provide(scope=Scope.REQUEST)
    async def get_session(
        self, pool: async_sessionmaker[AsyncSession]
    ) -> AsyncIterable[AsyncSession]:
        async with pool() as session:
            try:
                yield session
                await session.commit()
            except Exception as e:
                await session.rollback()
            else:
                await session.close()

    @provide(scope=Scope.APP)
    async def s3_client(self, config: Config) -> AsyncIterable[AioBaseClient]:
        session = AioSession()
        async with session.create_client(
            "s3",
            region_name=config.s3_region,
            aws_secret_access_key=config.s3_secret_key,
            aws_access_key_id=config.s3_access_key,
            endpoint_url=config.s3_url,
        ) as s3:
            yield s3

    @provide(scope=Scope.APP)
    async def storage(
        self, config: Config, client: AioBaseClient
    ) -> AnyOf[BaseStorage, S3Storage]:
        return S3Storage(bucket=config.s3_bucket, client=client)

    @provide(scope=Scope.REQUEST)
    async def publisher(self, broker: RedisBroker) -> AnyOf[BasePublisher, RedisPublisher]:
        return RedisPublisher(broker=broker)

    @provide(scope=Scope.REQUEST)
    async def repository(
        self, session: AsyncSession
    ) -> AnyOf[BaseReportRepository, SQLAlchemyReportRepository]:
        return SQLAlchemyReportRepository(session=session)

    @provide(scope=Scope.REQUEST)
    async def create_usecase(
        self,
        config: Config,
        task_repo: BaseReportRepository,
        storage: BaseStorage,
        publisher: BasePublisher,
    ) -> CreateReportUseCase:
        return CreateReportUseCase(
            repo=task_repo,
            storage=storage,
            publisher=publisher,
            storage_file_prefix=config.storage_file_prefix,
            pending_topic=config.redis_pending_stream,
        )

    @provide(scope=Scope.REQUEST)
    async def process_usecase(
        self,
        config: Config,
        storage: BaseStorage,
        publisher: BasePublisher,
    ) -> ProcessReportUseCase:
        return ProcessReportUseCase(
            storage=storage,
            storage_result_prefix=config.storage_result_prefix,
            result_topic=config.redis_completed_stream,
            failed_topic=config.redis_failed_stream,
            publisher=publisher,
        )

    @provide(scope=Scope.REQUEST)
    async def completed_usecase(
        self,
        task_repo: BaseReportRepository,
        storage: BaseStorage,
    ) -> CompletedReportUseCase:
        return CompletedReportUseCase(storage=storage, repo=task_repo)

    @provide(scope=Scope.REQUEST)
    async def failed_usecase(
        self,
        task_repo: BaseReportRepository,
        storage: BaseStorage,
    ) -> FailedReportUseCase:
        return FailedReportUseCase(storage=storage, repo=task_repo)
