"""经营风险检查模块。"""

from __future__ import annotations

from typing import TypeAlias, TypedDict

from ecommerce_automation.business_rules import BusinessRules, load_business_rules
from ecommerce_automation.statistics import StatisticsResult, get_order_statistics


RiskMessages: TypeAlias = list[str]


class RiskCheckResult(TypedDict):
    """经营风险检查结果。"""

    level: str
    score: int
    messages: RiskMessages
    risk_count: int


def calculate_rate(part: int | float, total: int | float) -> float:
    """计算比例，避免总数为 0 时出错。"""
    if total == 0:
        return 0.0
    return part / total


def determine_risk_level(score: int) -> str:
    """根据风险分数判断风险等级。"""
    if score == 0:
        return "normal"
    if score < 40:
        return "warning"
    return "critical"


def check_order_risks(
    statistics: StatisticsResult,
    rules: BusinessRules,
) -> RiskCheckResult:
    """根据订单统计结果和业务规则检查经营风险。"""
    total_orders = statistics["Total Orders"]
    total_sales = statistics["Total Sales"]
    refunded_orders = statistics["Refunded Orders"]
    cancelled_orders = statistics["Cancelled Orders"]

    risk_rules = rules["risk_rules"]
    min_sales = risk_rules["min_sales"]
    max_refund_rate = risk_rules["max_refund_rate"]
    max_cancel_rate = risk_rules["max_cancel_rate"]

    refund_rate = calculate_rate(refunded_orders, total_orders)
    cancel_rate = calculate_rate(cancelled_orders, total_orders)

    risk_score = 0
    risk_messages: RiskMessages = []

    if total_sales < min_sales:
        risk_score += 20
        risk_messages.append(
            f"⚠ 销售额偏低：今日销售额为 {total_sales:.2f} 元，低于 {min_sales:.2f} 元。"
        )

    if refund_rate > max_refund_rate:
        risk_score += 40
        risk_messages.append(
            f"⚠ 退款率偏高：今日退款率为 {refund_rate:.1%}，超过 {max_refund_rate:.1%}。"
        )

    if cancel_rate > max_cancel_rate:
        risk_score += 20
        risk_messages.append(
            f"⚠ 取消率偏高：今日取消率为 {cancel_rate:.1%}，超过 {max_cancel_rate:.1%}。"
        )

    if not risk_messages:
        risk_messages.append("✅ 今日经营数据正常，未发现明显风险。")

    return {
        "level": determine_risk_level(risk_score),
        "score": risk_score,
        "messages": risk_messages,
        "risk_count": sum(1 for message in risk_messages if message.startswith("⚠")),
    }


def get_order_risk_result() -> RiskCheckResult:
    """读取订单统计结果和业务规则，并返回风险检查结果。"""
    statistics = get_order_statistics()
    rules = load_business_rules()
    return check_order_risks(statistics, rules)


def get_order_risk_messages() -> RiskMessages:
    """读取订单风险检查结果，并返回风险消息。"""
    return get_order_risk_result()["messages"]