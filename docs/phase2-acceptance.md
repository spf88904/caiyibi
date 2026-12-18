# 阶段 2 验收记录

日期：2026-12-18（Asia/Shanghai）

## 范围

Excel 比价闭环：预对齐（商品名称+规格）、有效单价、缺失字段、最优标记、xlsx 导出、历史回看。不含语义对齐、账期折现、税率换算。

## 样例

- A：`test-data/supplier_a_螺丝.xlsx`（华东紧固件），运费 50，有交期；首行单价本地改为 21.5 并留存。
- B：`test-data/supplier_b_螺丝.xlsx`（南方标准件），运费 80，交期为空。

## 结果要点

1. 预对齐得到 3 个比价组（三颗螺丝规格一一对应）。
2. 有效单价公式 `(unit_price * quantity + shipping_cost) / quantity`：
   - 十字盘头机螺钉：A `(21.5*10+50)/10 = 26.5`；B `(17.2*10+80)/10 = 25.2`。
3. B 各行 `missing_fields` 含「交期」；结果页与导出均体现。
4. 部分组 B 单价更低但计入运费后 A 有效单价更优，综合提示会说明。
5. `GET /api/compare/{session_id}` 与历史列表可回看；`GET .../export` 下载 xlsx。

示例会话 id（本地）：`0ce314d2-6df9-4ce6-81f1-6264f023e951`。
