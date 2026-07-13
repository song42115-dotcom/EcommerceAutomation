"""Gemini AI Provider。"""

from __future__ import annotations

import time
from typing import Any

import requests
from requests import Response
from requests.exceptions import (
    ConnectionError as RequestsConnectionError,
    SSLError,
    Timeout,
)

from ecommerce_automation.ai_provider.base_provider import BaseProvider
from ecommerce_automation.logger import log_info


class GeminiProvider(BaseProvider):
    """Gemini Provider。"""

    def __init__(
        self,
        api_key: str,
        model: str,
        base_url: str,
        timeout: int,
        proxy_url: str = "",
    ) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.proxy_url = proxy_url

    def _send_request(
        self,
        url: str,
        headers: dict[str, str],
        payload: dict[str, Any],
        proxies: dict[str, str] | None,
    ) -> Response:
        """发送 Gemini 请求，临时网络异常时自动重试。"""

        max_attempts = 3

        for attempt in range(1, max_attempts + 1):
            try:
                return requests.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=self.timeout,
                    proxies=proxies,
                )

            except (
                SSLError,
                Timeout,
                RequestsConnectionError,
            ) as exc:
                if attempt == max_attempts:
                    raise RuntimeError(
                        f"Gemini 请求连续失败 {max_attempts} 次：{exc}"
                    ) from exc

                wait_seconds = attempt * 2

                log_info(
                    f"Gemini 请求第 {attempt} 次失败，"
                    f"{wait_seconds} 秒后重试"
                )

                time.sleep(wait_seconds)

        raise RuntimeError("Gemini 请求失败。")

    def call(self, prompt: str) -> str:
        """通过 REST API 调用 Gemini。"""

        log_info("调用 Gemini AI")

        url = (
            f"{self.base_url}/models/"
            f"{self.model}:generateContent"
        )

        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key,
        }

        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt,
                        }
                    ]
                }
            ]
        }

        proxies = None

        if self.proxy_url:
            proxies = {
                "http": self.proxy_url,
                "https": self.proxy_url,
            }

        response = self._send_request(
            url=url,
            headers=headers,
            payload=payload,
            proxies=proxies,
        )

        if not response.ok:
            raise ValueError(
                "Gemini 调用失败："
                f"HTTP {response.status_code}，"
                f"接口返回：{response.text}"
            )

        response_data: dict[str, Any] = response.json()

        try:
            analysis = (
                response_data["candidates"][0]
                ["content"]["parts"][0]["text"]
            )
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError(
                f"Gemini 返回数据格式异常：{response_data}"
            ) from exc

        if not isinstance(analysis, str) or not analysis.strip():
            raise ValueError(
                f"Gemini 未返回有效文本：{response_data}"
            )

        log_info("Gemini 返回分析结果")

        return analysis.strip()