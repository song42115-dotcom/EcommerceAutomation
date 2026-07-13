"""日志模块。"""

import logging
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOGS_DIR = PROJECT_ROOT / "logs"
LOG_FILE_PATH = LOGS_DIR / f"{datetime.now():%Y-%m-%d}.log"

LOGS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOG_FILE_PATH,
    filemode="a",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8",
    force=True,
)


def log_info(message: str) -> None:
    """记录普通信息日志。"""
    logging.info(message)


def log_warning(message: str) -> None:
    """记录警告日志。"""
    logging.warning(message)


def log_error(message: str) -> None:
    """记录错误日志。"""
    logging.error(message)
    