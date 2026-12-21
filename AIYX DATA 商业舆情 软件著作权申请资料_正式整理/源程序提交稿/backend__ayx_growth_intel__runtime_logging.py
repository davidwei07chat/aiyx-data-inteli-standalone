from __future__ import annotations

import logging
import time
from typing import Any

import requests


LOGGER_NAME = "aiyx.runtime"


def configure_runtime_logging() -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:
        return logger
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    return logger


def classify_collection_error(error: BaseException) -> str:
    text = str(error).lower()
    if "unexpected_eof_while_reading" in text or "sslerror" in text:
        return "network_tls_eof"
    if isinstance(error, requests.Timeout) or "timed out" in text:
        return "network_timeout"
    if isinstance(error, requests.HTTPError):
        return "network_http_error"
    if isinstance(error, requests.ConnectionError) or "connection" in text:
        return "network_connection_error"
    if "no usable items" in text:
        return "source_empty_response"
    return "collection_error"


def error_details(error: BaseException, started_at: float) -> dict[str, Any]:
    return {
        "error_type": type(error).__name__,
        "error_category": classify_collection_error(error),
        "duration_ms": round((time.perf_counter() - started_at) * 1000),
    }
