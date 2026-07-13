"""AI 经营分析模块。"""

from __future__ import annotations

from datetime import datetime

from ecommerce_automation.ai_client import call_ai
from ecommerce_automation.prompt_builder import (
    build_business_analysis_prompt,
)
from ecommerce_automation.risk_checker import RiskCheckResult
from ecommerce_automation.statistics import StatisticsResult


def generate_ai_analysis(
    statistics: StatisticsResult,
    risk_result: RiskCheckResult,
    report_date: datetime | None = None,
) -> str:
    """生成 AI 经营分析。"""

    # ① 构建 Prompt
    prompt = build_business_analysis_prompt(
        statistics=statistics,
        risk_result=risk_result,
        report_date=report_date,
    )

    # ② 调用 AI
    analysis = call_ai(prompt)

    return analysis