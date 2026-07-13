"""AI 客户端模块。"""

from __future__ import annotations

import json
from pathlib import Path

from ecommerce_automation.ai_provider.provider_factory import ProviderFactory
from ecommerce_automation.logger import log_info
from ecommerce_automation.order_reader import PROJECT_ROOT

AI_CONFIG_PATH = PROJECT_ROOT / "config" / "ai_config.json"


def _read_ai_config() -> dict:
    """读取 AI 配置。"""

    with AI_CONFIG_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def call_ai(prompt: str) -> str:
    """调用 AI 并返回分析结果。"""

    log_info("开始调用 AI Client")

    config = _read_ai_config()
    
    
    ai = ProviderFactory.create(config)

    return ai.call(prompt)

