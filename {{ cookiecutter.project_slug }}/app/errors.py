from __future__ import annotations


class AppError(Exception):
    def __init__(self, msg: str, *args: object) -> None:
        self.msg = msg
        super().__init__(msg, *args)


class NotFoundError(AppError):
    """Запрошенный объект не найден."""
