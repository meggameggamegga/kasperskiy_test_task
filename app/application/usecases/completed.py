from dataclasses import dataclass

from app.application.storage import BaseStorage
from app.domain.exceptions import ReportNotFoundError
from app.domain.repository import BaseReportRepository


@dataclass
class CompletedReportData:
    report_id: str
    file_path: str
    result_path: str


@dataclass
class CompletedReportUseCase:
    repo: BaseReportRepository
    storage: BaseStorage

    async def handle(self, data: CompletedReportData) -> None:
        """Логика для выполненой задачи"""
        report = await self.repo.get_by_id(data.report_id)
        if not report:
            raise ReportNotFoundError()

        report.completed(data.result_path)
        await self.repo.update(report)

        # Можно добавить логику удаления файлов
