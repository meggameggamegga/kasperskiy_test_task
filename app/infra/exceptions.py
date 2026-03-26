from dataclasses import dataclass

from app.application.exceptions import AppError


@dataclass
class InfraError(AppError):

    @property
    def message(self):
        return "Неожиданная ошибка инфраструктуры"


@dataclass
class RepoUnexpectedError(InfraError):

    @property
    def message(self):
        return "Неожиданная ошибка репозитория. Попробуйте позже"


@dataclass
class StorageUnexpectedError(InfraError):

    @property
    def message(self):
        return "Неожиданная ошибка хранилища. Попробуйте позже"
