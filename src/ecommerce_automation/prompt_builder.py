"""AI 提示词构建模块。"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from ecommerce_automation.order_reader import PROJECT_ROOT

from ecommerce_automation.risk_checker import RiskCheckResult
from ecommerce_automation.statistics import StatisticsResult

BUSINESS_ANALYSIS_PROMPT_PATH = (
    PROJECT_ROOT / "config" / "business_analysis_prompt.txt"
)

def _read_prompt_template(
    template_path: Path = BUSINESS_ANALYSIS_PROMPT_PATH,
) -> str:
    """读取 Prompt 模板。"""
    if not template_path.exists():
        raise FileNotFoundError(f"找不到 Prompt 模板：{template_path}")

    return template_path.read_text(encoding="utf-8")


def _format_risk_messages(
    risk_result: RiskCheckResult,
) -> str:
    """格式化风险提示。"""
    return "\n".join(
        f"- {message}"
        for message in risk_result["messages"]
    )


def build_business_analysis_prompt(
    statistics: StatisticsResult,
    risk_result: RiskCheckResult,
    report_date: datetime | None = None,
) -> str:
    """构建经营日报 AI 分析提示词。"""
    current_date = report_date or datetime.now()
    date_text = current_date.strftime("%Y-%m-%d")
    template = _read_prompt_template()

    return template.format(
        report_date=date_text,
        total_orders=statistics["Total Orders"],
        total_sales=f"{statistics['Total Sales']:.2f}",
        completed_orders=statistics["Completed Orders"],
        refunded_orders=statistics["Refunded Orders"],
        cancelled_orders=statistics["Cancelled Orders"],
        risk_level=risk_result["level"],
        risk_score=risk_result["score"],
        risk_count=risk_result["risk_count"],
        risk_messages=_format_risk_messages(risk_result),
    )