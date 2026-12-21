from __future__ import annotations

import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import requests


LOGGER_NAME = "aiyx.runtime"


def configure_runtime_logging() -> logging.Logger:
    """配置运行时日志系统，自动创建日志目录和文件"""
    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:
        return logger

    # 创建日志目录
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    # 生成日志文件名：时间戳 + aiyx intel + runtime log
    current_time = datetime.now().strftime("%Y%m%d%H%M")
    log_filename = f"{current_time} aiyx intel runtime log.log"
    log_file = logs_dir / log_filename

    # 同时创建一个当前日志的符号链接，方便API读取
    current_log_link = logs_dir / "runtime_current.log"

    # 配置文件处理器
    file_handler = logging.FileHandler(log_file, encoding="utf-8", mode="a")
    file_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S"))
    logger.addHandler(file_handler)

    # 配置控制台处理器（UTF-8编码）
    import sys
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S"))
    logger.addHandler(console_handler)

    logger.setLevel(logging.INFO)
    logger.propagate = False

    # 创建当前日志链接文件（覆盖写入）
    try:
        if current_log_link.exists():
            current_log_link.unlink()
        # Windows 不支持符号链接，直接复制文件路径引用
        current_log_link.write_text(str(log_file.absolute()), encoding="utf-8")
    except Exception:
        pass

    logger.info(f"运行日志系统已启动，日志文件：{log_file}")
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
