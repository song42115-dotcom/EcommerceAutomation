"""飞书机器人报告发送模块。"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any

import requests

from ecommerce_automation.excel_report import DAILY_EXCEL_REPORT_PATH
from ecommerce_automation.ai_analyzer import generate_ai_analysis
from ecommerce_automation.logger import log_error, log_info, log_warning
from ecommerce_automation.order_reader import PROJECT_ROOT
from ecommerce_automation.report_generator import DAILY_REPORT_PATH
from ecommerce_automation.risk_checker import get_order_risk_result
from ecommerce_automation.statistics import get_order_statistics


# 飞书机器人密钥配置文件路径。真实 webhook 不应提交到代码仓库。
SECRETS_PATH = PROJECT_ROOT / "config" / "secrets.json"

# 飞书机器人发送文本消息的固定消息类型。
FEISHU_MESSAGE_TYPE = "text"


def _read_report(report_path: Path = DAILY_REPORT_PATH) -> str:
    """读取每日 Markdown 报告内容。"""
    if not report_path.exists():
        raise FileNotFoundError(f"找不到每日报告文件：{report_path}")
    return report_path.read_text(encoding="utf-8")


def _read_feishu_webhook(secrets_path: Path = SECRETS_PATH) -> str:
    """从 secrets.json 中读取飞书机器人 webhook。"""
    if not secrets_path.exists():
        raise FileNotFoundError(
            f"找不到密钥配置文件：{secrets_path}。请创建 config/secrets.json 并配置 feishu_webhook。"
        )

    with secrets_path.open("r", encoding="utf-8") as secrets_file:
        secrets: Any = json.load(secrets_file)

    if not isinstance(secrets, dict):
        raise ValueError("config/secrets.json 必须是 JSON 对象。")

    webhook = secrets.get("feishu_webhook")
    if not isinstance(webhook, str) or not webhook.strip():
        raise ValueError("config/secrets.json 缺少有效的 feishu_webhook。")

    return webhook.strip()


def _build_text_message() -> dict[str, object]:
    """构造面向管理层的飞书日报摘要消息。"""
    statistics = get_order_statistics()
    risk_result = get_order_risk_result()
    risk_level = risk_result["level"]
    risk_score = risk_result["score"]
    risk_messages = risk_result["messages"]
    ai_analysis = generate_ai_analysis(
    statistics=statistics,
    risk_result=risk_result,
    )

    level_text_map = {
        "normal": "🟢 风险等级：正常",
        "warning": "🟡 风险等级：注意",
        "critical": "🔴 风险等级：严重",
    }

    status_text = level_text_map[risk_level]

    report_date = datetime.now().strftime("%Y-%m-%d")

    text = "\n".join(
        [
            f"📊 每日经营日报（{report_date}）",
            "",
            status_text,
            "",
            "————————————",
            "核心指标",
            f"- 总订单数：{statistics['Total Orders']}",
            f"- 总销售额：{statistics['Total Sales']:.2f}",
            f"- 已完成订单数：{statistics['Completed Orders']}",
            f"- 退款订单数：{statistics['Refunded Orders']}",
            f"- 已取消订单数：{statistics['Cancelled Orders']}",
            "",
            "经营风险",
            *[f"- {message}" for message in risk_messages],
            "",
            f"风险分：{risk_score}",
            "",
            "AI经营分析",
            ai_analysis,
            "",
            "————————————",
            "详细报表请查看附件。",
        ]
    )

    return {
        "msg_type": FEISHU_MESSAGE_TYPE,
        "content": {
            "text": text,
        },
    }


def send_daily_report() -> bool:
    """发送每日报告到飞书机器人，成功返回 True，失败返回 False。"""
    log_info("开始发送飞书日报")

    try:
        _read_report()
        webhook = _read_feishu_webhook()
        payload = _build_text_message()

        response = requests.post(webhook, json=payload, timeout=10)
        response.raise_for_status()

        response_data = response.json()
        if response_data.get("code") != 0:
            log_warning(f"飞书接口返回失败：{response_data}")
            print(f"飞书消息发送失败，接口返回：{response_data}")
            return False

        log_info("飞书每日报告发送成功")
        print("飞书每日报告发送成功。")
        return True

    except FileNotFoundError as exc:
        log_error(f"飞书报告发送失败：{exc}")
        print(f"飞书报告发送失败：{exc}")
    except ValueError as exc:
        log_error(f"飞书报告发送失败：{exc}")
        print(f"飞书报告发送失败：{exc}")
    except requests.Timeout:
        log_error("飞书报告发送失败：请求超时")
        print("飞书报告发送失败：请求超时。")
    except requests.RequestException as exc:
        log_error(f"飞书报告发送失败：网络请求异常：{exc}")
        print(f"飞书报告发送失败：网络请求异常：{exc}")
    except json.JSONDecodeError as exc:
        log_error(f"飞书报告发送失败：JSON 解析异常：{exc}")
        print(f"飞书报告发送失败：JSON 解析异常：{exc}")

    return False
