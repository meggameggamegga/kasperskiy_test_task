from abc import ABC, abstractmethod

from app.domain.events import BaseEvent


class BasePublisher(ABC):

    @abstractmethod
    async def publish(self, event: BaseEvent, topic: str): ...
