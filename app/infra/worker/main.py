from dishka import make_async_container
from dishka.integrations.faststream import setup_dishka
from faststream import FastStream
from faststream.redis import RedisBroker

from app.infra.config import Config, get_config
from app.infra.di import AppProvider
from app.infra.worker.consumer import router


def create_app() -> FastStream:
    """Создание процесса воркеров"""
    config = get_config()
    broker = RedisBroker(url=config.redis_url)
    container = make_async_container(AppProvider(), context={Config: config, RedisBroker: broker})
    app = FastStream(broker)

    broker.include_router(router=router)

    setup_dishka(container, app, finalize_container=True, auto_inject=True)
    return app
