from faststream.redis import RedisBroker

from app.application.publisher import BasePublisher
from app.domain.events import BaseEvent


class RedisPublisher(BasePublisher):
    """Публикует Event в конкретный стрим"""

    def __init__(self, broker: RedisBroker):
        self.broker = broker

    async def publish(self, data: BaseEvent, topic: str):
        await self.broker.publish(message=data, stream=topic)
