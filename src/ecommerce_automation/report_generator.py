"""每日订单报告生成模块。"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from ecommerce_automation.ai_analyzer import generate_ai_analysis
from ecommerce_automation.order_reader import PROJECT_ROOT
from ecommerce_automation.risk_checker import get_order_risk_result
from ecommerce_automation.statistics import StatisticsResult, get_order_statistics


# 每日报告输出路径。
DAILY_REPORT_PATH = PROJECT_ROOT / "reports" / "daily_report.md"
AI_ANALYSIS_PATH = PROJECT_ROOT / "reports" / "ai_analysis.txt"

def format_daily_report(
    statistics: StatisticsResult,
    risk_messages: list[str],
    ai_analysis: str,
    generated_at: datetime | None = None,
) -> str:
    """将订单统计结果、风险提示和 AI 分析格式化为 Markdown 报告。"""
    report_time = generated_at or datetime.now()
    report_time_text = report_time.strftime("%Y-%m-%d %H:%M:%S")

    return "\n".join(
        [
            "# 每日订单统计报告",
            "",
            f"生成时间：{report_time_text}",
            "",
            "## 核心指标",
            "",
            f"- 总订单数：{statistics['Total Orders']}",
            f"- 总销售额：{statistics['Total Sales']:.2f}",
            f"- 已完成订单数：{statistics['Completed Orders']}",
            f"- 退款订单数：{statistics['Refunded Orders']}",
            f"- 已取消订单数：{statistics['Cancelled Orders']}",
            "",
            "## 经营风险提示",
            "",
            *[f"- {message}" for message in risk_messages],
            "",
            "## AI 经营分析",
            "",
            ai_analysis,
            "",
        ]
    )


def save_report(content: str, output_path: Path = DAILY_REPORT_PATH) -> None:
    """将 Markdown 报告保存到 reports 目录。"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")


def save_ai_analysis(
    content: str,
    output_path: Path = AI_ANALYSIS_PATH,
) -> None:
    """
    保存 AI 分析结果。
    """

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        content,
        encoding="utf-8",
    )

def generate_daily_report(output_path: Path = DAILY_REPORT_PATH) -> Path:
    """生成每日订单报告，并返回报告文件路径。"""
    statistics = get_order_statistics()
    risk_result = get_order_risk_result()
    risk_messages = risk_result["messages"]

    ai_analysis = generate_ai_analysis(
        statistics=statistics,
        risk_result=risk_result,
    )

    report_content = format_daily_report(
        statistics=statistics,
        risk_messages=risk_messages,
        ai_analysis=ai_analysis,
    )

    save_ai_analysis(ai_analysis)

    save_report(
    report_content,
    output_path,
)

    return output_path