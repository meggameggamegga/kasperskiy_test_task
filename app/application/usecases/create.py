from dataclasses import dataclass
from typing import AsyncIterable

from fastapi import UploadFile

from app.application.publisher import BasePublisher
from app.application.storage import BaseStorage
from app.domain.entity import DocumentFile, Report
from app.domain.events import ReportCreatedEvent
from app.domain.repository import BaseReportRepository


@dataclass
class CreateReportData:
    filename: str
    size: int
    content_type: str


@dataclass
class CreateReportUseCase:
    repo: BaseReportRepository
    storage: BaseStorage
    publisher: BasePublisher
    storage_file_prefix: str
    pending_topic: str

    async def handle(
        self,
        data: CreateReportData,
        upload_file: UploadFile,
    ) -> Report:
        """Логика обработки файла и отправка на создание отчета воркерам"""

        doc_file = DocumentFile.create(data.filename, data.content_type, data.size)

        file_stream = self._stream_read_file(upload_file)

        doc_file_path = await self.storage.save_chunks(
            file_id=doc_file.id,
            file_stream=file_stream,
            prefix=self.storage_file_prefix,
        )

        report = Report.create(source_file_path=doc_file_path)
        await self.repo.add(report)

        await self.publisher.publish(
            ReportCreatedEvent(report_id=report.id, file_path=report.source_file_path),
            self.pending_topic,
        )
        return report

    async def _stream_read_file(self, upload_file: UploadFile) -> AsyncIterable[bytes]:
        try:
            while True:
                chunk = await upload_file.read(10 * 1024 * 1024)  # type: ignore
                if not chunk:
                    break
                yield chunk
        finally:
            await upload_file.close()
