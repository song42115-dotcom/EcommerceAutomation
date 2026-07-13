"""订单统计模块。"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import TypeAlias, TypedDict

from ecommerce_automation.business_rules import BusinessRules, load_business_rules
from ecommerce_automation.order_reader import CLEANED_ORDERS_PATH
from ecommerce_automation.logger import log_info

StatisticValue: TypeAlias = int | float
StatisticsResult: TypeAlias = dict[str, StatisticValue]


class OrderRecord(TypedDict):
    """统计逻辑使用的订单数据结构。"""

    order_id: str
    amount: float
    status: str


def _parse_amount(value: str, order_id: str) -> float:
    """将订单金额转换为小数，失败时带上订单编号方便定位。"""
    try:
        return float(value)
    except ValueError as exc:
        raise ValueError(f"订单 {order_id} 的字段“订单金额”无法转换为小数：{value}") from exc


def normalize_order_for_statistics(row: dict[str, str]) -> OrderRecord:
    """将 CSV 文本行转换为统计逻辑需要的结构。"""
    order_id = row.get("订单编号", "").strip() or "未知订单编号"

    return {
        "order_id": order_id,
        "amount": _parse_amount(row.get("订单金额", "").strip(), order_id),
        "status": row.get("订单状态", "").strip(),
    }


def read_cleaned_orders(input_path: Path = CLEANED_ORDERS_PATH) -> list[OrderRecord]:
    """读取 cleaned 订单文件，并转换为统计模块需要的数据结构。"""
    if not input_path.exists():
        raise FileNotFoundError(f"找不到清洗后的订单文件：{input_path}")

    # utf-8-sig 可以兼容由 order_reader 输出的带 BOM CSV 文件。
    with input_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        return [normalize_order_for_statistics(row) for row in reader]


def calculate_order_statistics(
    orders: list[OrderRecord],
    rules: BusinessRules,
) -> StatisticsResult:
    """根据订单列表计算核心统计指标，不处理任何文件读写。"""
    total_orders = len(orders)
    sales_statuses = set(rules["sales_statuses"])
    refund_statuses = set(rules["refund_statuses"])
    excluded_statuses = set(rules["excluded_statuses"])

    # Total Sales 只统计业务规则中定义为有效销售的订单状态。
    total_sales = sum(order["amount"] for order in orders if order["status"] in sales_statuses)
    completed_orders = sum(1 for order in orders if order["status"] in sales_statuses)
    refunded_orders = sum(1 for order in orders if order["status"] in refund_statuses)

    # Cancelled Orders 目前只统计“已取消”，但先确认它属于排除状态，避免和配置规则冲突。
    cancelled_orders = sum(
        1
        for order in orders
        if order["status"] == "已取消" and order["status"] in excluded_statuses
    )

    return {
        "Total Orders": total_orders,
        "Total Sales": round(total_sales, 2),
        "Completed Orders": completed_orders,
        "Refunded Orders": refunded_orders,
        "Cancelled Orders": cancelled_orders,
    }


def get_order_statistics(input_path: Path = CLEANED_ORDERS_PATH) -> StatisticsResult:
    """读取清洗后订单数据，并返回统计结果。"""
    log_info("开始统计订单数据")

    orders = read_cleaned_orders(input_path)
    log_info(f"读取清洗后订单数量：{len(orders)}")

    rules = load_business_rules()
    statistics = calculate_order_statistics(orders, rules)

    log_info(
        "订单统计完成："
        f"总订单数={statistics['Total Orders']}，"
        f"总销售额={statistics['Total Sales']:.2f}，"
        f"退款订单数={statistics['Refunded Orders']}，"
        f"已取消订单数={statistics['Cancelled Orders']}"
    )

    return statistics
