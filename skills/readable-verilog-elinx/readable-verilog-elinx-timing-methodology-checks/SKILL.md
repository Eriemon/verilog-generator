---
name: readable-verilog-elinx-timing-methodology-checks
description: Review eHiway eLinx SDC coverage, clock relationships and setup and hold evidence from the relevant implementation stage.
metadata:
  version: "v1.0.0"
---

# 中科亿海微 eLinx · 时序约束与路径覆盖检查

对照 eLinx 实际生效的 SDC 和实现报告核对时钟覆盖、约束例外及路径裕量。

## 输入与适用范围

取得准确的器件、阶段、工作角、实现读入的 SDC 与原始时钟/路径报告。只有适配报告时先取得时序明细。

## 工程操作

1. 将端口、PLL 节点、派生域和跨域信号与真实网表关联。对用户给出的外设时序要求核对单位、边沿和 min/max。
2. 逐域检查约束未命中、未分析端点、setup 与 hold，以及是否因范围过宽的例外排除了目标路径。
3. 报告缺项时说明还需导出哪一类证据；修订后按相同器件、阶段和角复验路径及覆盖。

## 从 eLinx 实现证据建立时序结论

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 输入身份 | 取得本轮 SDC、实现阶段和器件；核实时钟对象由哪个端口或原语产生。 | 只有适配摘要、延迟测量或仿真通过时，先要求原始路径与时钟报告。 |
| 覆盖 | 按域追发起和捕获寄存器，对外部接口列输入/输出预算、参考沿及例外；校验未受约束端点。 | 一条最差路径不能解释另一个未覆盖的域。 |
| 比较 | 保持相同工作角与实现条件，再对两种检查分别取裕量和最差端点。 | 缺少报告字段应标为未知，不在转录文件中填零。 |

### 判断一次约束修正是否真正有效

后端采用指定 VQM 时，将报告中的时钟和目标端口映射到这个网表保留的对象。若逻辑名经综合折叠，先检查约束匹配条目及未约束端点，再比较实现的裕量。

## 执行入口

- [check_timing_readback.py](scripts/check_timing_readback.py)：对单时钟约束及转录的布线后读数检查周期、覆盖和建立/保持裕量；不代替完整 STA。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_timing_readback.py <规格.json> <报告字段.json>
```

## 验收与停止条件

交付可追溯的时钟/角/路径组结论。吞吐实测、综合资源和功能仿真不提供布线后裕量。

## 本技能示例

用 `$readable-verilog-elinx-timing-methodology-checks 检查当前 eLinx 工程的两组时钟和实现报告，指出未覆盖端点及最差路径的发起/捕获时钟。` 调用。具体输入、正反例和复现命令见[报告读回、时钟覆盖与负裕量反例](examples/workflows.md)。

## 官方文档依据

- [亿海微产品手册：eLinx 软件](https://www.ehiway.cn/uploads_file/20231020/20231020174030_390.pdf#page=10)
