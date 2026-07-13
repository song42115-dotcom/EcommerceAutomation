"""业务规则配置加载模块。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import TypedDict


# 项目根目录：当前文件位于 src/ecommerce_automation/，向上两级回到项目根目录。
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 业务规则配置文件路径。
BUSINESS_RULES_PATH = PROJECT_ROOT / "config" / "business_rules.json"


class RiskRules(TypedDict):
    """经营风险判断使用的规则结构。"""

    min_sales: float
    max_refund_rate: float
    max_cancel_rate: float


class BusinessRules(TypedDict):
    """订单统计和经营风险判断使用的业务规则结构。"""

    sales_statuses: list[str]
    refund_statuses: list[str]
    excluded_statuses: list[str]
    risk_rules: RiskRules


REQUIRED_RULE_KEYS: tuple[str, ...] = (
    "sales_statuses",
    "refund_statuses",
    "excluded_statuses",
    "risk_rules",
)


def _validate_status_list(data: object, key: str) -> list[str]:
    """校验某个规则字段是否为字符串列表。"""
    if not isinstance(data, list) or not all(isinstance(item, str) for item in data):
        raise ValueError(f"业务规则字段“{key}”必须是字符串列表。")
    return data


def _validate_risk_rules(data: object) -> RiskRules:
    """校验经营风险规则配置。"""
    if not isinstance(data, dict):
        raise ValueError("业务规则字段“risk_rules”必须是 JSON 对象。")

    required_keys = ("min_sales", "max_refund_rate", "max_cancel_rate")
    missing_keys = [key for key in required_keys if key not in data]
    if missing_keys:
        missing_text = "、".join(missing_keys)
        raise ValueError(f"业务规则字段“risk_rules”缺少必要字段：{missing_text}")

    min_sales = data["min_sales"]
    max_refund_rate = data["max_refund_rate"]
    max_cancel_rate = data["max_cancel_rate"]

    if not isinstance(min_sales, (int, float)):
        raise ValueError("risk_rules.min_sales 必须是数字。")
    if not isinstance(max_refund_rate, (int, float)):
        raise ValueError("risk_rules.max_refund_rate 必须是数字。")
    if not isinstance(max_cancel_rate, (int, float)):
        raise ValueError("risk_rules.max_cancel_rate 必须是数字。")

    return {
        "min_sales": float(min_sales),
        "max_refund_rate": float(max_refund_rate),
        "max_cancel_rate": float(max_cancel_rate),
    }


def load_business_rules(config_path: Path = BUSINESS_RULES_PATH) -> BusinessRules:
    """从 JSON 文件读取业务规则，并校验必要字段。"""
    if not config_path.exists():
        raise FileNotFoundError(f"找不到业务规则配置文件：{config_path}")

    with config_path.open("r", encoding="utf-8") as config_file:
        raw_rules = json.load(config_file)

    if not isinstance(raw_rules, dict):
        raise ValueError("业务规则配置必须是 JSON 对象。")

    missing_keys = [key for key in REQUIRED_RULE_KEYS if key not in raw_rules]
    if missing_keys:
        missing_text = "、".join(missing_keys)
        raise ValueError(f"业务规则配置缺少必要字段：{missing_text}")

    # 统一在加载阶段完成规则校验，让统计逻辑只关心已经可信的规则。
    return {
    "sales_statuses": _validate_status_list(
        raw_rules["sales_statuses"],
        "sales_statuses",
    ),
    "refund_statuses": _validate_status_list(
        raw_rules["refund_statuses"],
        "refund_statuses",
    ),
    "excluded_statuses": _validate_status_list(
        raw_rules["excluded_statuses"],
        "excluded_statuses",
    ),
    "risk_rules": _validate_risk_rules(
        raw_rules["risk_rules"],
    ),
}
