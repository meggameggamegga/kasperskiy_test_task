from abc import ABC
from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True)
class BaseEvent(ABC):
    EVENT_TITLE: ClassVar[str]


@dataclass(frozen=True)
class ReportCreatedEvent(BaseEvent):
    report_id: str
    file_path: str
    EVENT_TITLE: ClassVar[str] = "New created report"


@dataclass(frozen=True)
class ReportCompletedEvent(BaseEvent):
    report_id: str
    file_path: str
    result_path: str
    EVENT_TITLE: ClassVar[str] = "Report completed"


@dataclass(frozen=True)
class ReportFailedEvent(BaseEvent):
    report_id: str
    error_msg: str
    EVENT_TITLE: ClassVar[str] = "Report failed"
