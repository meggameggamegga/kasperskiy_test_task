from dataclasses import dataclass

from app.application.storage import BaseStorage
from app.domain.exceptions import ReportNotFoundError
from app.domain.repository import BaseReportRepository


@dataclass
class FailedReportData:
    report_id: str
    error_msg: str


@dataclass
class FailedReportUseCase:
    repo: BaseReportRepository
    storage: BaseStorage

    async def handle(self, data: FailedReportData) -> None:
        """Логика если прозошла ошибка обрабокти отчета"""
        report = await self.repo.get_by_id(data.report_id)
        if not report:
            raise ReportNotFoundError()

        report.failed(data.error_msg)
        await self.repo.update(report)
