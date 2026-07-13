"""运行订单读取与清洗流程。"""

from __future__ import annotations

import sys
from pathlib import Path


# 脚本位于 scripts/，向上一级是项目根目录。
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

# 将 src 加入模块搜索路径，确保脚本可以直接从项目根目录运行。
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ecommerce_automation.order_reader import CLEANED_ORDERS_PATH, process_orders


def main() -> None:
    """命令行入口：处理订单文件并打印结果。"""
    total_orders = process_orders()
    print(f"订单清洗完成，共处理 {total_orders} 条订单。")
    print(f"输出文件：{CLEANED_ORDERS_PATH}")


if __name__ == "__main__":
    main()
