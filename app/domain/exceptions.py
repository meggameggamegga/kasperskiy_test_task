from dataclasses import dataclass

from app.application.exceptions import AppError


@dataclass
class DomainError(AppError):

    @property
    def message(self):
        return "Неожиданная ошибка правил"


@dataclass
class FileTypeNotValidError(DomainError):
    allowed_type: str

    @property
    def message(self):
        return f"Поддерживаемый тип файла {self.allowed_type}"


@dataclass
class FileContentTypeNotValidError(DomainError):
    allowed_content_type: str

    @property
    def message(self):
        return f"Поддерживаемый контент файла {self.allowed_content_type}"


@dataclass
class FileEmptyError(DomainError):

    @property
    def message(self):
        return "Файл пуст"


@dataclass
class ReportNotFoundError(DomainError):

    @property
    def message(self):
        return "Отчет не найден"
