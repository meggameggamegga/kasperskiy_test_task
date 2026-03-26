from datetime import datetime

from fastapi import APIRouter, UploadFile
from dishka.integrations.fastapi import inject, FromDishka
from pydantic import BaseModel

from app.application.usecases.create import CreateReportUseCase, CreateReportData
from app.domain.entity import Report

router = APIRouter()


class CreateReportResponseSchema(BaseModel):
    report_id: str
    status: str

    @classmethod
    def from_entity(cls, entity: Report) -> "CreateReportResponseSchema":
        return cls(report_id=entity.id, status=str(entity.status))


class ReportStatusResponseSchema(BaseModel):
    report_id: str
    status: str
    created_at: datetime
    updated_at: datetime
    result_file_path: str | None = None
    error_message: str | None = None

    @classmethod
    def from_entity(cls, report: Report):
        return cls(
            report_id=report.id,
            status=str(report.status),
            created_at=report.created_at,
            updated_at=report.updated_at,
            result_file_path=report.result_file_path,
            error_message=report.error_msg,
        )


@router.get("/healthcheck")
async def healthcheck():
    return {"ok": True}


@router.post("/report/export", response_model=CreateReportResponseSchema)
@inject
async def create_report(
    upload_file: UploadFile,
    usecase: FromDishka[CreateReportUseCase],
) -> CreateReportResponseSchema:
    report = await usecase.handle(
        data=CreateReportData(
            filename=upload_file.filename,  # type: ignore
            size=upload_file.size,  # type: ignore
            content_type=upload_file.content_type,  # type: ignore
        ),
        upload_file=upload_file,
    )
    return CreateReportResponseSchema.from_entity(report)
