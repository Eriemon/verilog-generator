---
name: readable-verilog-pds-timing-methodology-checks
description: Use when checking Pango FDC clocks and timing exceptions or interpreting setup, hold, and endpoint coverage for a clock pair in a routed PDS timing report.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · 时序约束与路径覆盖检查

使用 FDC、约束加载日志和 PDS RTR 报告检查时钟、路径覆盖和建立/保持裕量。

## 输入与适用范围

确认器件、实现阶段与工作角，取得相应的 FDC、当前工程和本轮完整报告。没有 RTR 时先按目标原生流程生成。

## 工程操作

1. 对照 Clock Summary 核对主时钟、周期与派生时钟对象，再检查 I/O 预算、跨域关系、时序例外和未约束端点。
2. 对每个需要验收的路径组分别查 setup 与 hold。相同名字出现在某一列不能证明是目标的同域路径；详细路径需核对两个时钟、边沿与角。
3. 把问题分成约束对象缺失、覆盖不足和实际负裕量；修正后在相同实现及角重跑并检查报告结尾。

## 从 RTR 摘要到一条可解释的原始路径

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 确认报告 | 找到本轮 report_timing 的结束记录、Clock Summary 与分析角；周期单位和同名时钟出现次数需核实。 | 截断或重复拼接的报告不能作为完整结果。 |
| 识别路径组 | 先按源/目的时钟和角定位 Setup 与 Hold Summary 行，再查端点数量、最差裕量、总负裕量及违例端点。 | 跨域同名命中、零端点或只有一种分析类型均不能证明同域条件满足。 |
| 回溯约束 | 从详细路径取 Startpoint、Endpoint、边沿和 Path Type，与 FDC 的 generated clock、exception 和 I/O 预算逐项比较。 | 仅同域配对通过，不代表所有路径组、跨域结构或板外接口通过。 |

### 判断一次约束修正是否真正有效

从 FDC 命中的时钟对出发，在同一份实现报告中按 launch/capture 时钟分别提取最差 setup 与 hold 路径。若筛选后没有路径或同名时钟实际来自另一端点，应报告覆盖缺口并展示筛选条件。

## 执行入口

- [check_timing.py](scripts/check_timing.py)：在 RTR 中核对指定时钟周期及各角同域 setup/hold 行；不代表所有域或全部 I/O 已验收。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_timing.py <报告.rtr> --clock <目标时钟> --period <周期ns>
```

## 验收与停止条件

交付报告路径、约束命中、路径组及剩余违规。单个 clock_pair_met 只说明检查器覆盖的同域记录。

## 本技能示例

用 `$readable-verilog-pds-timing-methodology-checks 检查当前 .pds 工程的两组时钟和实现报告，指出未覆盖端点及最差路径的发起/捕获时钟。` 调用。具体输入、正反例和复现命令见[报告读回、时钟覆盖与负裕量反例](examples/workflows.md)。

## 官方文档依据

- [HMIC_H IP 用户指南，Clock Constraints](https://www.pangomicro.com/en/uploads/89243576_1711509733.pdf#page=32)
- [PDS 官方软件及随附手册入口](https://www.pangomicro.com/resources/software/pds/)
