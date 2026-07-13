"""读取并清洗订单 CSV 数据。"""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import TypeAlias


# 项目根目录：当前文件位于 src/ecommerce_automation/，向上两级回到项目根目录。
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 原始订单数据路径。
RAW_ORDERS_PATH = PROJECT_ROOT / "data" / "raw" / "sample_orders.csv"

# 清洗后订单数据输出路径。
CLEANED_ORDERS_PATH = PROJECT_ROOT / "data" / "processed" / "orders_cleaned.csv"

# 订单文件必须包含的字段。
REQUIRED_COLUMNS: tuple[str, ...] = (
    "订单编号",
    "店铺",
    "商品名称",
    "SKU",
    "数量",
    "单价",
    "订单金额",
    "下单时间",
    "订单状态",
)

# 清洗后的订单字段值类型：CSV 输出时会自动转换为文本。
OrderValue: TypeAlias = str | int | float
OrderRow: TypeAlias = dict[str, OrderValue]


def validate_columns(fieldnames: list[str] | None) -> None:
    """校验 CSV 表头是否包含订单数据所需字段。"""
    if fieldnames is None:
        raise ValueError("订单 CSV 文件缺少表头。")

    missing_columns = [column for column in REQUIRED_COLUMNS if column not in fieldnames]
    if missing_columns:
        missing_text = "、".join(missing_columns)
        raise ValueError(f"订单 CSV 文件缺少必要字段：{missing_text}")


def _convert_int(value: str, column: str, order_id: str) -> int:
    """将字段转换为整数，失败时带上订单编号方便定位问题。"""
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"订单 {order_id} 的字段“{column}”无法转换为整数：{value}") from exc


def _convert_float(value: str, column: str, order_id: str) -> float:
    """将字段转换为浮点数，失败时带上订单编号方便定位问题。"""
    try:
        return float(value)
    except ValueError as exc:
        raise ValueError(f"订单 {order_id} 的字段“{column}”无法转换为小数：{value}") from exc


def _validate_order_time(value: str, order_id: str) -> str:
    """校验下单时间格式，当前要求为 YYYY-MM-DD HH:MM:SS。"""
    try:
        datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
    except ValueError as exc:
        raise ValueError(
            f"订单 {order_id} 的字段“下单时间”格式错误，应为 YYYY-MM-DD HH:MM:SS：{value}"
        ) from exc
    return value


def clean_row(row: dict[str, str]) -> OrderRow:
    """清洗单行订单数据：保留必要字段，去除空白，并完成基础类型规范化。"""
    cleaned_text = {column: row.get(column, "").strip() for column in REQUIRED_COLUMNS}
    order_id = cleaned_text["订单编号"] or "未知订单编号"

    # 数值字段在写出前先转换为明确类型，避免金额、数量等字段带着脏数据进入后续流程。
    return {
        "订单编号": order_id,
        "店铺": cleaned_text["店铺"],
        "商品名称": cleaned_text["商品名称"],
        "SKU": cleaned_text["SKU"],
        "数量": _convert_int(cleaned_text["数量"], "数量", order_id),
        "单价": _convert_float(cleaned_text["单价"], "单价", order_id),
        "订单金额": _convert_float(cleaned_text["订单金额"], "订单金额", order_id),
        "下单时间": _validate_order_time(cleaned_text["下单时间"], order_id),
        "订单状态": cleaned_text["订单状态"],
    }


def read_orders(input_path: Path = RAW_ORDERS_PATH) -> list[OrderRow]:
    """读取原始订单 CSV，并返回清洗后的订单列表。"""
    if not input_path.exists():
        raise FileNotFoundError(f"找不到原始订单文件：{input_path}")

    # utf-8-sig 可以兼容带 BOM 的 CSV 文件，方便后续用 Excel 打开或导出。
    with input_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        validate_columns(reader.fieldnames)
        return [clean_row(row) for row in reader]


def save_orders(
    orders: list[OrderRow],
    output_path: Path = CLEANED_ORDERS_PATH,
) -> None:
    """将清洗后的订单数据保存到 processed 目录。"""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # 使用 utf-8-sig 输出，方便 Windows Excel 正确识别中文表头和内容。
    with output_path.open("w", encoding="utf-8-sig", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerows(orders)


def process_orders(
    input_path: Path = RAW_ORDERS_PATH,
    output_path: Path = CLEANED_ORDERS_PATH,
) -> int:
    """执行订单读取、字段校验、基础清洗和文件保存，返回处理订单数量。"""
    orders = read_orders(input_path)
    save_orders(orders, output_path)
    return len(orders)
