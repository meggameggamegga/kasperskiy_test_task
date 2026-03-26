from abc import ABC, abstractmethod

from app.domain.entity import Report


class BaseReportRepository(ABC):
    """Интерфейс репозитория Report"""

    @abstractmethod
    async def add(self, report: Report) -> None: ...

    @abstractmethod
    async def update(self, report: Report) -> None: ...

    @abstractmethod
    async def get_by_id(self, report_id: str) -> Report | None: ...
