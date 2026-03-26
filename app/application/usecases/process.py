from dataclasses import dataclass
from io import BytesIO
import logging
import re

from openpyxl import Workbook
import pymorphy3

from app.application.publisher import BasePublisher
from app.application.storage import BaseStorage
from app.domain.events import ReportCompletedEvent, ReportFailedEvent

logger = logging.getLogger(__name__)


@dataclass
class ProcessReportData:
    report_id: str
    file_path: str


@dataclass
class ProcessReportUseCase:
    storage: BaseStorage
    storage_result_prefix: str
    result_topic: str
    failed_topic: str
    publisher: BasePublisher

    def __post_init__(self):
        self._morph = pymorphy3.MorphAnalyzer()
        self._word_pattern = re.compile(r"[а-яА-ЯёЁa-zA-Z]+")

    def _prepare_row(self, row: str) -> list[str]:
        """Убирает символы из строк только слова"""
        words = []
        for match in self._word_pattern.finditer(row):
            word = match.group().lower()
            if word and not word.isdigit():
                words.append(word)
        return words

    async def handle(self, data: ProcessReportData) -> ReportCompletedEvent:
        """Логика обрабокти файла и создания отчета в Excel"""
        try:
            stats: dict[str, dict] = {}  # {total: int, lines: {line_idx: count}}
            cached: dict[str, str] = {}
            row_num = 0

            async for line_bytes in self.storage.read_lines(data.file_path):  # type: ignore
                await self._process_row(line_bytes, stats, row_num, cached)
                row_num += 1

            excel_bytes = await self._create_excel(stats)

            result_path = await self.storage.save(
                file_id=data.report_id,
                file_bytes=excel_bytes,
                prefix=self.storage_result_prefix,
                ext="xlsx",
            )

            return ReportCompletedEvent(
                report_id=data.report_id,
                file_path=data.file_path,
                result_path=result_path,
            )
        except Exception as exc:
            logger.warning(
                "Ошибка обработки отчета report_id=%s error=%s",
                data.report_id,
                str(exc),
            )
            await self.publisher.publish(
                ReportFailedEvent(report_id=data.report_id, error_msg=str(exc)),
                self.failed_topic,
            )
            raise exc

    async def _process_row(
        self, row_bytes: bytes, stats: dict[str, dict], row_num: int, cached: dict[str, str]
    ) -> None:
        """Единица процесса для строки"""
        decoded_row = row_bytes.decode("utf-8", errors="ignore")
        clean_words = self._prepare_row(decoded_row)

        for word in clean_words:

            if word not in cached:
                lemma = self._morph.parse(word)[0].normal_form
                cached[word] = lemma

            lemma = cached[word]

            if lemma not in stats:
                stats[lemma] = {"total": 0, "lines": {}}

            stats[lemma]["total"] += 1
            stats[lemma]["lines"][row_num] = stats[lemma]["lines"].get(row_num, 0) + 1

    async def _create_excel(self, stats: dict[str, dict]) -> bytes:
        """Создает EXCEL со статой"""

        wb = Workbook(write_only=True)
        ws = wb.create_sheet()

        ws.append(
            [
                "Словоформа",
                "Кол-во во всём документе",
                "Кол-во в каждой строке",
            ]
        )

        for lemma, data in sorted(stats.items()):
            total = data["total"]

            lines_dict = data.get("lines", {})

            if lines_dict:
                max_line_idx = max(lines_dict.keys())
                line_counts = [str(lines_dict.get(i, 0)) for i in range(max_line_idx + 1)]
            else:
                line_counts = ["0"]

            ws.append(
                [
                    lemma,
                    total,
                    ",".join(line_counts),
                ]
            )

        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
