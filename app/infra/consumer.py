from dishka.integrations.faststream import FromDishka
from faststream.redis import RedisRouter

from app.application.usecases.completed import CompletedReportData, CompletedReportUseCase
from app.application.usecases.failed import FailedReportData, FailedReportUseCase
from app.domain.events import ReportCompletedEvent, ReportFailedEvent
from app.infra.config import get_config


router = RedisRouter()
config = get_config()


@router.subscriber(stream=config.redis_completed_stream)
async def consume_completed(
    data: ReportCompletedEvent, usecase: FromDishka[CompletedReportUseCase]
):
    """Обрабатывает сообщения из стрима с Completed"""
    await usecase.handle(
        CompletedReportData(
            report_id=data.report_id,
            file_path=data.file_path,
            result_path=data.result_path,
        )
    )


@router.subscriber(stream=config.redis_failed_stream)
async def consume_failed(data: ReportFailedEvent, usecase: FromDishka[FailedReportUseCase]):
    """Обрабатывает сообщения из стрима с Failed"""
    await usecase.handle(FailedReportData(report_id=data.report_id, error_msg=data.error_msg))
