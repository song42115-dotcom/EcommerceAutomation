"""Mock AI Provider。"""

from __future__ import annotations

from ecommerce_automation.ai_provider.base_provider import BaseProvider
from ecommerce_automation.logger import log_info


class MockProvider(BaseProvider):
    """Mock AI Provider。"""

    def call(self, prompt: str) -> str:
        """模拟 AI 返回经营分析。"""

        log_info("调用 Mock AI")

        analysis = """
今日整体经营情况较为稳定，订单量和销售额均已形成有效统计，暂未发现明显经营风险。

从当前数据来看，退款订单和取消订单数量较低，整体经营状态正常。建议后续继续关注退款率和取消率变化，避免异常订单比例上升影响整体经营表现。

经营建议：
1. 持续关注退款订单原因，及时发现商品或服务问题。
2. 观察订单转化情况，保持当前稳定经营节奏。
3. 后续可结合历史数据，进一步分析销售趋势和经营变化。
""".strip()

        log_info("Mock AI 返回分析结果")

        return analysis