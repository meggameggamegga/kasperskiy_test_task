from datetime import datetime

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.domain.entity import Report, ReportStatus


class Base(DeclarativeBase):
    __abstract__ = True


class TimestampMixin:

    created_at: Mapped[datetime] = mapped_column(default=datetime.now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        default=datetime.now,
        onupdate=datetime.now,
        nullable=False,
    )


class ReportModel(Base, TimestampMixin):
    __tablename__ = "reports"

    id: Mapped[str] = mapped_column(primary_key=True)
    status: Mapped[str]
    source_file_path: Mapped[str]
    result_file_path: Mapped[str | None] = mapped_column(nullable=True, default=None)
    error_msg: Mapped[str | None] = mapped_column(nullable=True, default=None)

    @classmethod
    def from_entity(cls, report: Report) -> "ReportModel":
        return cls(
            id=report.id,
            status=str(report.status),
            source_file_path=report.source_file_path,
            result_file_path=report.result_file_path,
            error_msg=report.error_msg,
        )

    def to_entity(self) -> Report:
        return Report(
            id=self.id,
            status=ReportStatus(self.status),
            source_file_path=self.source_file_path,
            result_file_path=self.result_file_path,
            error_msg=self.error_msg,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )
