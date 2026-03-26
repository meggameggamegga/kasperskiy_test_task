import os
from faststream.redis import RedisRouter, StreamSub
from dishka.integrations.faststream import FromDishka

from app.application.usecases.process import ProcessReportData, ProcessReportUseCase
from app.domain.events import ReportCompletedEvent, ReportCreatedEvent
from app.infra.config import get_config


router = RedisRouter()
config = get_config()


@router.subscriber(
    stream=StreamSub(
        stream=config.redis_pending_stream,
        group=config.redis_groupname,
        consumer=f"worker-{os.getpid()}",
    )
)
@router.publisher(
    stream=config.redis_completed_stream,
)
async def consume_reports(
    event: ReportCreatedEvent, usecase: FromDishka[ProcessReportUseCase]
) -> ReportCompletedEvent:
    """Слушает pending стрим отчетов и отправляет в completed если обработано"""
    completed_event = await usecase.handle(
        ProcessReportData(
            report_id=event.report_id,
            file_path=event.file_path,
        )
    )
    return completed_event
