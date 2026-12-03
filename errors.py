"""Исключения приложения.
Сообщение любого AppError написано для пользователя и показывается в окне с ошибкой как есть.
"""


class AppError(Exception):
    """Базовое исключение приложения."""


class ValidationError(AppError):
    """Некорректные данные, введённые пользователем."""


class BusinessRuleError(AppError):
    """Нарушено правило работы системы (занятый водитель, дубликат и т. п.)."""


class DatabaseUnavailableError(AppError):
    """Сервер PostgreSQL недоступен или параметры подключения неверны."""


class DatabaseOperationError(AppError):
    """Прочая ошибка при выполнении операции в базе данных."""
