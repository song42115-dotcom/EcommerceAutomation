"""每日订单 Excel 报表生成模块。"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from ecommerce_automation.logger import log_info
from ecommerce_automation.order_reader import PROJECT_ROOT
from ecommerce_automation.risk_checker import get_order_risk_result
from ecommerce_automation.statistics import get_order_statistics


DAILY_EXCEL_REPORT_PATH = PROJECT_ROOT / "reports" / "daily_report.xlsx"
AI_ANALYSIS_PATH = PROJECT_ROOT / "reports" / "ai_analysis.txt"


def _read_ai_analysis() -> str:
    """
    读取 AI 分析结果。
    """

    if not AI_ANALYSIS_PATH.exists():
        return "暂无AI经营分析"

    return AI_ANALYSIS_PATH.read_text(
        encoding="utf-8"
    )
    
    
def _setup_worksheet(worksheet) -> None:
    """设置工作表基础信息。"""
    worksheet.title = "每日经营日报"


def _write_title(worksheet) -> None:
    """写入 Excel 报表标题和生成时间。"""
    worksheet["A1"] = "📊 每日经营日报"
    worksheet["A1"].font = Font(size=16, bold=True)
    worksheet["A1"].alignment = Alignment(horizontal="center")
    worksheet.merge_cells("A1:E1")

    worksheet["A2"] = f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    worksheet["A2"].font = Font(size=10)
    worksheet["A2"].alignment = Alignment(horizontal="center")
    worksheet.merge_cells("A2:E2")


def _create_table_styles() -> tuple[PatternFill, Font, Border]:
    """创建表格常用样式。"""
    header_fill = PatternFill(fill_type="solid", fgColor="4F81BD")
    header_font = Font(bold=True, color="FFFFFF")
    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )
    return header_fill, header_font, thin_border


def _write_statistics(worksheet, statistics, risk_result) -> None:
    """写入核心指标区域。"""
    level_map = {
        "normal": "🟢 正常",
        "warning": "🟡 注意",
        "critical": "🔴 严重",
    }

    header_fill, header_font, thin_border = _create_table_styles()

    rows = [
        ("指标", "数值"),
        ("总订单数", statistics["Total Orders"]),
        ("总销售额", statistics["Total Sales"]),
        ("已完成订单数", statistics["Completed Orders"]),
        ("退款订单数", statistics["Refunded Orders"]),
        ("已取消订单数", statistics["Cancelled Orders"]),
        ("风险等级", level_map[risk_result["level"]]),
        ("风险分", f"{risk_result['score']} 分"),
    ]

    for row_index, row_data in enumerate(rows, start=3):
        worksheet.cell(row=row_index, column=1, value=row_data[0])
        worksheet.cell(row=row_index, column=2, value=row_data[1])
        worksheet.cell(row=row_index, column=1).border = thin_border
        worksheet.cell(row=row_index, column=2).border = thin_border

    worksheet["A3"].fill = header_fill
    worksheet["B3"].fill = header_fill
    worksheet["A3"].font = header_font
    worksheet["B3"].font = header_font

    worksheet["B5"].number_format = "¥#,##0.00"


def _write_risk_section(worksheet, risk_result) -> None:
    """写入经营风险提示区域。"""
    risk_start_row = 12

    worksheet[f"A{risk_start_row}"] = "经营风险提示"
    worksheet[f"A{risk_start_row}"].font = Font(bold=True)

    worksheet[f"A{risk_start_row + 1}"] = f"共发现风险：{risk_result['risk_count']} 项"
    worksheet[f"A{risk_start_row + 1}"].font = Font(bold=True)

    for index, message in enumerate(risk_result["messages"], start=risk_start_row + 2):
        worksheet.cell(row=index, column=1, value=message)
        worksheet.merge_cells(start_row=index, start_column=1, end_row=index, end_column=5)


def _write_ai_analysis(worksheet, ai_analysis: str) -> None:
    """写入 AI 经营分析。"""

    start_row = 17

    worksheet[f"A{start_row}"] = "AI 经营分析"
    worksheet[f"A{start_row}"].font = Font(bold=True)

    for index, line in enumerate(ai_analysis.splitlines(), start=start_row + 1):
        worksheet.cell(row=index, column=1, value=line)
        worksheet.merge_cells(
            start_row=index,
            start_column=1,
            end_row=index,
            end_column=5,
        )

def _set_column_widths(worksheet) -> None:
    """设置列宽。"""
    worksheet.column_dimensions["A"].width = 22
    worksheet.column_dimensions["B"].width = 18
    worksheet.column_dimensions["C"].width = 16
    worksheet.column_dimensions["D"].width = 16
    worksheet.column_dimensions["E"].width = 16


def generate_excel_report(output_path: Path = DAILY_EXCEL_REPORT_PATH) -> Path:
    """生成每日订单 Excel 报表，并返回报表路径。"""
    log_info("开始生成 Excel 报表")

    statistics = get_order_statistics()

    print("statistics:")
    print(type(statistics))
    print(statistics)


    risk_result = get_order_risk_result()

    print("risk_result:")
    print(type(risk_result))
    print(risk_result)


    ai_analysis = _read_ai_analysis()

    print("ai_analysis:")
    print(type(ai_analysis))
    print(ai_analysis)
    
    workbook = Workbook()
    worksheet = workbook.active

    _setup_worksheet(worksheet)
    _write_title(worksheet)
    _write_statistics(worksheet, statistics, risk_result)
    _write_risk_section(worksheet, risk_result)
    _write_ai_analysis(
    worksheet,
    ai_analysis,
    )
    _set_column_widths(worksheet)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output_path)

    log_info(f"Excel 报表生成成功：{output_path}")

    return output_path
    