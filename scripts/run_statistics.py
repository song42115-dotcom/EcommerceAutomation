"""运行订单统计流程。"""

from __future__ import annotations

import sys
from pathlib import Path


# 脚本位于 scripts/，向上一级是项目根目录。
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

# 将 src 加入模块搜索路径，确保脚本可以直接从项目根目录运行。
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ecommerce_automation.statistics import get_order_statistics


def main() -> None:
    """命令行入口：打印可读的订单统计摘要。"""
    statistics = get_order_statistics()

    print("订单统计摘要")
    print("-" * 24)
    print(f"总订单数：{statistics['Total Orders']}")
    print(f"总销售额：{statistics['Total Sales']:.2f}")
    print(f"已完成订单：{statistics['Completed Orders']}")
    print(f"退款订单：{statistics['Refunded Orders']}")
    print(f"已取消订单：{statistics['Cancelled Orders']}")


if __name__ == "__main__":
    main()
