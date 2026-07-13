# 电商订单经营分析自动化系统设计

## 1. 设计目标

项目面向电商经营日报场景，通过影刀 RPA 编排 Python 模块，减少订单数据整理、经营指标统计、风险检查、AI 解读、报告生成和消息通知中的重复操作。

当前版本采用本地 CSV 作为数据入口，重点实现一条可演示的数据处理闭环。仓库没有电商平台自动登录、网页爬虫或真实订单 API；影刀 `.flow` 文件也不在仓库内，RPA 编排以 `RPA流程设计.md` 为准。

## 2. 总体架构

系统按职责分为五层：

1. **流程编排层**：影刀 RPA 负责任务顺序、子流程调用与执行调度。
2. **数据处理层**：Python 读取订单 CSV，校验字段、数值类型和下单时间格式，输出清洗后的 CSV。
3. **经营分析层**：按配置口径计算订单指标，并根据销售额、退款率和取消率阈值进行风险评分与分级。
4. **AI 与报告层**：通过 Mock 或 Gemini Provider 生成经营分析，输出 Markdown 和 Excel 报告。
5. **通知层**：通过飞书机器人 Webhook 发送文本日报摘要。

```text
影刀 RPA
   ↓
订单 CSV → 数据校验与清洗 → 指标统计 → 风险检测 → AI 分析
                                                ↓
                                  Markdown / Excel 报告
                                                ↓
                                      飞书文本消息
```

## 3. 数据流与文件边界

- 输入：`data/raw/sample_orders.csv`
- 清洗输出：`data/processed/orders_cleaned.csv`
- AI 文本：`reports/ai_analysis.txt`
- Markdown 日报：`reports/daily_report.md`
- Excel 日报：`reports/daily_report.xlsx`
- 运行日志：`logs/YYYY-MM-DD.log`

原始数据与清洗数据分目录保存，报告与日志分别进入独立目录。当前处理范围为单个 CSV 批次，没有数据库持久化和历史趋势计算。

## 4. 核心模块

### 4.1 订单数据处理

`src/ecommerce_automation/order_reader.py` 校验订单 CSV 的九个必要字段，清理字段首尾空白，将数量、单价和订单金额转换为数值，并检查下单时间是否符合 `YYYY-MM-DD HH:MM:SS`。

模块遇到无效数值或时间格式时会抛出异常，不会自动修复或跳过异常行。

### 4.2 订单统计

`statistics.py` 读取清洗后的 CSV，使用 `business_rules.json` 中的状态列表确定有效销售、退款与排除订单，输出总订单数、有效销售额、已完成订单数、退款订单数和已取消订单数。

### 4.3 业务规则与风险检测

`business_rules.py` 负责加载和校验 JSON 规则；`risk_checker.py` 对最低销售额、退款率上限和取消率上限进行检查，累计风险分并输出风险等级与提示。

### 4.4 AI 分析

`prompt_builder.py` 从配置目录读取 Prompt 模板并填充统计、风险和日期信息。`ai_provider/` 当前提供 Mock 和 Gemini 两个 Provider，由 `ai_config.json` 选择。Gemini 实现通过 REST API 调用，并对部分临时网络错误进行最多三次尝试。

### 4.5 报告生成

`report_generator.py` 生成 Markdown 日报与独立 AI 分析文本；`excel_report.py` 使用 `openpyxl` 生成包含核心指标、风险提示和 AI 文本的 Excel 报告。

### 4.6 飞书通知

`feishu_sender.py` 从本地 `config/secrets.json` 读取机器人 Webhook，发送包含核心指标、风险结果和 AI 分析的文本消息。当前没有实现文件上传，因此 Excel 报告不会作为附件实际发送。

## 5. 配置设计

- `config/business_rules.json`：订单状态口径与风险阈值；
- `config/business_analysis_prompt.txt`：AI 经营分析模板；
- `config/ai_config.json`：AI Provider 和调用参数；
- `config/config.json`：基础项目、日志和路径配置；
- `config/secrets.json`：飞书 Webhook 的本地配置，不应纳入版本控制。

当前业务模块的主要路径由代码根据项目根目录构造，`config/config.json` 中的路径项尚未成为各模块的统一运行时配置来源。

## 6. 运行入口

系统主要通过影刀 `主流程.flow` 进行业务编排。

主流程负责按照业务顺序调用以下子流程：

1. `01_Download_Order`
   - 获取订单原始数据

2. `02_Process_Order`
   - 订单数据清洗和处理

3. `03_Generate_Report`
   - 生成经营日报 Markdown 报告

4. `05_Excel_Report`
   - 生成 Excel 经营分析报告

5. `04_Send_Report`
   - 通过飞书 Webhook 发送日报消息

`scripts` 目录提供 Python 模块测试入口，用于开发阶段验证各功能模块。

## 7. 已知工程边界

- `requirements.txt` 当前只声明 `requests`，尚未声明 Excel 模块使用的 `openpyxl`；
- `tests/` 当前没有自动化测试用例；
- 数据库目录为预留结构，尚无数据库实现；
- AI 与飞书功能依赖外部网络及本地有效凭据；
- 示例报告是运行产物，不代表实时经营数据。

## 8. 演进方向

- 在获得授权后接入真实电商 API，并保留文件导入作为可替换数据源；
- 引入数据库，沉淀订单、经营指标、风险事件与报告历史；
- 增加统一的端到端运行入口和自动化测试；
- 建设 Web 管理后台，提供任务状态、规则配置和历史报告查询；
- 扩展多店铺、商品、SKU 与时间趋势分析；
- 实现飞书文件上传和失败重试/告警机制。
