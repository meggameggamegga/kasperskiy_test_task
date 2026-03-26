from dataclasses import dataclass, field
from datetime import datetime
import enum
import uuid

from app.domain.exceptions import (
    FileContentTypeNotValidError,
    FileEmptyError,
    FileTypeNotValidError,
)


class ReportStatus(str, enum.Enum):
    PENDING = "PENDING"
    FAILED = "FAILED"
    COMPLETED = "COMPLETED"

    def __str__(self):
        return self.value


@dataclass
class DocumentFile:

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    filename: str = field(kw_only=True)
    size: int = field(kw_only=True)
    content_type: str = field(kw_only=True)

    @classmethod
    def create(cls, filename: str, content_type: str, size: int):
        if not filename.endswith(".txt"):
            raise FileTypeNotValidError(".txt")
        if content_type != "text/plain":
            raise FileContentTypeNotValidError("text/plain")
        if size == 0:
            raise FileEmptyError()
        return cls(filename=filename, size=size, content_type=content_type)


@dataclass
class Report:

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: ReportStatus = ReportStatus.PENDING
    source_file_path: str = field(kw_only=True)

    result_file_path: str | None = None
    error_msg: str | None = None  

    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    @classmethod
    def create(cls, source_file_path: str):
        return cls(source_file_path=source_file_path)

    def completed(self, result_file_path: str):
        self.result_file_path = result_file_path
        self.status = ReportStatus.COMPLETED

    def failed(self, error_msg: str):
        self.status = ReportStatus.FAILED
        self.error_msg = error_msg
