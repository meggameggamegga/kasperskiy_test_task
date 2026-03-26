from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entity import Report
from app.domain.repository import BaseReportRepository
from app.infra.db.models import ReportModel
from app.infra.exceptions import RepoUnexpectedError


@dataclass
class SQLAlchemyReportRepository(BaseReportRepository):
    session: AsyncSession

    async def add(self, report: Report) -> None:
        model = ReportModel.from_entity(report)
        self.session.add(model)
        try:
            await self.session.flush((model,))
        except Exception as exc:
            raise RepoUnexpectedError() from exc

    async def update(self, report: Report) -> None:
        model = ReportModel.from_entity(report)
        try:
            await self.session.merge(model)
        except Exception as exc:
            raise RepoUnexpectedError() from exc

    async def get_by_id(self, report_id: str) -> Report | None:
        report = await self.session.get(ReportModel, report_id)
        return report.to_entity() if report else None
