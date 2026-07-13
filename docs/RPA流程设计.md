# 电商订单经营分析自动化 RPA 流程设计

> 本文描述影刀中的外部流程编排。影刀 `.flow` 文件不在本项目目录中。本仓库不包含电商后台登录、爬虫或真实订单接口，`01_Download_Order` 代表由 RPA 环境负责的数据准备节点。

## 一、主流程

流程名称：`主流程.flow`

设计执行顺序：

```text
01_Download_Order
        ↓
02_Process_Order
        ↓
03_Generate_Report
    │
    ├── 06_Risk_Check
    │
    └── 07_AI_Analysis
        ↓
05_Excel_Report
        ↓
04_Send_Report
```

说明：当前 Python 的 `generate_daily_report()` 内部已经调用订单统计、风险检测和 AI 分析，并同时写入 AI 分析文本。因此，影刀落地时应避免对同一功能重复执行；以上编号保留现有 RPA 设计的节点划分，具体调用方式以影刀实际流程配置为准。

## 二、子流程说明

### 01_Download_Order

- **作用**：在 RPA 流程中准备订单原始数据。
- **预期输出**：`data/raw/sample_orders.csv`
- **实现边界**：仓库内只包含示例 CSV 和 Python 读取逻辑，不包含真实平台下载实现；下载或文件搬运操作由外部影刀流程配置承担。

### 02_Process_Order

- **作用**：调用 Python 完成订单数据校验和清洗。
- **输入**：`data/raw/sample_orders.csv`
- **输出**：`data/processed/orders_cleaned.csv`
- **实际功能**：校验必要字段、去除文本首尾空白、转换数量与金额类型、校验下单时间格式。
- **Python 入口**：`scripts/run_order_reader.py`

遇到无效的数值或时间格式时，当前代码会抛出异常，不会自动修复或跳过异常行。

### 03_Generate_Report

- **作用**：生成经营日报 Markdown 和 AI 分析文本。
- **输入**：清洗后的订单数据、业务规则、AI 配置和 Prompt 模板。
- **输出**：`reports/daily_report.md`、`reports/ai_analysis.txt`
- **内容**：核心指标、风险提示和 AI 经营分析。
- **Python 入口**：`scripts/run_report_generator.py`

当前入口内部会完成统计、风险检测和 AI 分析，并非只做 Markdown 格式化。

### 06_Risk_Check

- **作用**：按业务规则进行经营风险检测。
- **输入**：订单统计结果、`config/business_rules.json`。
- **检测项**：销售额是否低于阈值、退款率是否高于阈值、取消率是否高于阈值。
- **输出**：风险等级、风险分数、风险数量和风险提示。
- **Python 模块**：`src/ecommerce_automation/risk_checker.py`

### 07_AI_Analysis

- **作用**：根据订单统计和风险结果生成经营分析文本。
- **输入**：统计结果、风险结果、`config/business_analysis_prompt.txt`。
- **输出**：AI 经营分析文本。
- **实现方式**：Python 根据 `config/ai_config.json` 选择 Mock 或 Gemini Provider。
- **Python 模块**：`src/ecommerce_automation/ai_analyzer.py`

### 05_Excel_Report

- **作用**：生成 Excel 经营报告。
- **输入**：订单统计结果、风险结果、`reports/ai_analysis.txt`。
- **输出**：`reports/daily_report.xlsx`
- **内容**：核心指标、风险分析、AI 分析。
- **实现方式**：Python 使用 `openpyxl` 生成。
- **Python 函数**：`ecommerce_automation.excel_report.generate_excel_report()`

### 04_Send_Report

- **作用**：通过飞书机器人发送经营日报文本摘要。
- **前置条件**：`reports/daily_report.md` 存在，且本地 `config/secrets.json` 已配置有效的 `feishu_webhook`。
- **输出**：飞书群文本消息。
- **Python 函数**：`ecommerce_automation.feishu_sender.send_daily_report()`

当前代码没有实现 Markdown 或 Excel 文件上传，因此不会实际发送报告附件。

## 三、RPA 与 Python 职责划分

### 影刀 RPA 负责

- 自动化流程编排；
- 子流程调用；
- 任务执行与调度；
- 在外部环境中准备原始订单文件；
- 串联 Python 模块的执行顺序。

### Python 负责

- CSV 数据读取、字段校验与基础清洗；
- 订单指标统计；
- 配置化风险检测；
- AI Prompt 构建与 Provider 调用；
- Markdown 和 Excel 报告生成；
- 飞书机器人文本消息发送；
- 运行日志记录。

## 四、业务数据流向

```text
RPA 准备订单 CSV
        ↓
data/raw/sample_orders.csv
        ↓
Python 数据校验与清洗
        ↓
data/processed/orders_cleaned.csv
        ↓
订单统计 + 风险检测 + AI 分析
        ↓
reports/daily_report.md
reports/ai_analysis.txt
reports/daily_report.xlsx
        ↓
飞书机器人文本通知
```

## 五、异常与安全注意事项

- 原始 CSV 缺少字段或数据格式错误时，Python 流程会抛出异常，RPA 应捕获退出状态并记录失败信息；
- Gemini 和飞书依赖外部网络，RPA 应对超时或接口失败设置告警；
- API Key、Webhook 和代理地址属于环境配置，不应硬编码后提交到公开仓库；
- 飞书发送会产生真实外部消息，测试流程应使用测试群或 Mock 配置；
- RPA 应避免重复调用日报生成、风险检测和 AI 分析，以免重复请求 AI 或产生重复日志。
