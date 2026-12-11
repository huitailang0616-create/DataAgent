# NL2SQL 评测模块

对 DataAgent 的 Text-to-SQL 能力做执行准确率（Execution Accuracy）评测：
不比对 SQL 文本，而是把 Agent 生成的 SQL 的执行结果集与标准 SQL 的结果集比对
（忽略行序和列名，容忍 Agent 多返回的 id 列，数值允许浮点误差）。

## 题集

`questions.json` 共 25 题，基于仓库自带电商演示库的真实表结构：
简单单表 8 题 / 中等多表聚合 9 题 / 复杂多跳与口径 8 题。
其中 GMV、客单价、复购用户为口径题，依赖业务术语配置是否生效。

## 运行

前置：后端以 h2 配置运行（8065），模型与数据源已配置并初始化。

```powershell
py eval\run_eval.py baseline   # 改前基线
py eval\run_eval.py after      # 改后对比
py eval\run_eval.py smoke 1,19 # 只跑指定题号
```

脚本通过后端 SSE 接口（nl2sqlOnly 模式）逐题提问，捕获最终执行的 SQL 与结果集；
标准结果由脚本内嵌的演示数据副本在 SQLite 上执行标准 SQL 得到。
输出 `results-<label>.json` 与 `report-<label>.md`（总准确率 + 分档准确率 + 逐题明细）。

## 基线结果（2026-12-11）

改前基线 20/25 = 80.0%（简单 7/8、中等 8/9、复杂 5/8）。
5 道错题全部为口径/术语类：擅自添加订单状态过滤 2 题（Q7、Q25），
术语缺失导致要求澄清、未生成 SQL 3 题（Q16 客单价、Q19 GMV、Q20 复购用户）。
排查中发现业务术语向量召回的 ID 类型 bug（Long 与 Integer 过滤不匹配），修复后配合
术语扩展与 SQL 生成 Prompt 的口径规则 + few-shot，再跑同一题集对比。
