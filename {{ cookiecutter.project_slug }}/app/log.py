from __future__ import annotations

import logging
import logging.config
from logging import getLogger
from typing import TYPE_CHECKING

import structlog
from structlog.typing import FilteringBoundLogger

import settings

if TYPE_CHECKING:
    from structlog.types import EventDict, Processor

    from settings import LogLevel, Settings

type Logger = FilteringBoundLogger | structlog.stdlib.BoundLogger

stdlib_logger = getLogger()

# сдвиг уровня логгера относительно LOG_LEVEL:
# +10 = на ступень тише приложения, -10 = на ступень громче.
LOGGERS: dict[str, int] = {
    "": 0,
    "uvicorn": 0,
    "uvicorn.error": 0,
    "uvicorn.access": 0,
    {% if cookiecutter.include_db %}
    "sqlalchemy.engine": 10,
    "sqlalchemy.pool": 10,
    "sqlalchemy.dialects": 10,
    {% endif %}
}


def _level_int(level: LogLevel) -> int:
    if isinstance(level, int):
        return level
    return logging.getLevelNamesMapping()[level.upper()]


def add_service_name(service_name: str) -> Processor:
    """
    Return a processor that stamps the service name into the event dict.
    """

    def _add_service_name(_logger: logging.Logger, _method_name: str, event_dict: EventDict) -> EventDict:
        event_dict["service-name"] = service_name
        return event_dict

    return _add_service_name


def get_logger_config(settings: Settings) -> dict[str, object]:
    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        add_service_name(settings.SERVICE_NAME),
        structlog.stdlib.add_logger_name,
        structlog.processors.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.stdlib.ExtraAdder([]),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.ExceptionRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.EventRenamer("msg"),
    ]

    log_renderer: structlog.types.Processor
    wrapper_class: type[Logger]
    log_level = _level_int(settings.LOG_LEVEL)
    handler_level = min(log_level + shift for shift in LOGGERS.values())

    if settings.JSON_LOGS:
        log_renderer = structlog.processors.JSONRenderer()
        wrapper_class = structlog.make_filtering_bound_logger(log_level)
    else:
        log_renderer = structlog.dev.ConsoleRenderer()
        wrapper_class = structlog.stdlib.BoundLogger

    config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "standard": {
                "()": structlog.stdlib.ProcessorFormatter,
                "foreign_pre_chain": shared_processors,
                "processors": [
                    structlog.stdlib.ProcessorFormatter.remove_processors_meta,
                    log_renderer,
                ],
            },
        },
        "handlers": {
            "default": {
                "level": handler_level,
                "formatter": "standard",
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stdout",  # Default is stderr
            },
        },
        "loggers": {
            k: {
                "handlers": ["default"],
                "level": log_level + shift,
                "propagate": False,
            }
            for k, shift in LOGGERS.items()
        },
    }

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=wrapper_class,
        cache_logger_on_first_use=True,
    )

    logging.config.dictConfig(config)

    return config


def get_logger(name: str = "root", **kwargs: object) -> Logger:
    if not structlog.is_configured():
        get_logger_config(settings.SETTINGS)
    logger: Logger = structlog.get_logger(name, **kwargs)
    return logger
