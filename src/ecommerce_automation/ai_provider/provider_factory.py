"""AI Provider 工厂。"""

from __future__ import annotations

from typing import Any

from ecommerce_automation.ai_provider.base_provider import BaseProvider
from ecommerce_automation.ai_provider.gemini_provider import GeminiProvider
from ecommerce_automation.ai_provider.mock_provider import MockProvider


class ProviderFactory:
    """根据配置创建 AI Provider。"""

    @staticmethod
    def create(config: dict[str, Any]) -> BaseProvider:
        """根据 AI 配置创建对应 Provider。"""
        provider = config.get("provider")

        if provider == "mock":
            return MockProvider()

        if provider == "gemini":
            api_key = config.get("api_key")
            model = config.get("model")
            base_url = config.get("base_url")
            timeout = config.get("timeout", 30)
            proxy_url = config.get("proxy_url", "")

            if not isinstance(api_key, str) or not api_key.strip():
                raise ValueError("Gemini 配置缺少有效的 api_key。")

            if not isinstance(model, str) or not model.strip():
                raise ValueError("Gemini 配置缺少有效的 model。")

            if not isinstance(base_url, str) or not base_url.strip():
                raise ValueError("Gemini 配置缺少有效的 base_url。")

            if not isinstance(timeout, int) or timeout <= 0:
                raise ValueError("Gemini 配置的 timeout 必须是正整数。")
            
            if not isinstance(proxy_url, str):
                raise ValueError("Gemini 配置的 proxy_url 必须是字符串。")

            return GeminiProvider(
                api_key=api_key.strip(),
                model=model.strip(),
                base_url=base_url.strip(),
                timeout=timeout,
                proxy_url=proxy_url.strip(),
            )