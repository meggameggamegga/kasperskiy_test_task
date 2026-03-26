from dataclasses import dataclass


@dataclass
class AppError(Exception):

    @property
    def message(self):
        return "Неожиданная ошибка приложения"
