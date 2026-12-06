---
name: readable-verilog-gowin-timing-methodology-checks
description: Check clocks, generated clocks, I/O delays, exceptions and path coverage in Gowin placement and routing timing reports.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · 时序约束与路径覆盖检查

检查 Gowin 设计约束、时钟关系和布局布线后路径是否支持目标时序结论。

## 输入与适用范围

收集活动 GPRJ、已启用 SDC、P&R 的 Timing Analysis Report，以及板级接口最小/最大时序要求。

## 工程操作

1. 用 Timing Constraints Editor 查看主时钟、派生源、倍分频和实际命中对象；确认工具默认时钟与板上实际时钟的关系。
2. 按域和方向核对 I/O 延迟、跨域设置、例外与未约束端点。报告中的负 slack 与约束本身可以为负的预算值含义不同。
3. 对负裕量定位起点、终点、检查类型和工作角。修改后按同阶段重跑，比对两种检查与范围，避免用例外掩盖有效路径。

## 检查约束取值、方向和命中范围

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 主/派生时钟 | 从 Timing Constraints Editor 追主时钟到 PLL、分频器输出及用户端点，比较约束和报告中的源、周期、边沿。 | 末级频率等于输入也可能有派生关系，不能自动合并时钟。 |
| I/O 与例外 | 在每个同步方向分别检查 min/max、参考时钟和总线位覆盖，指出 false path 或 clock groups 的实际命中范围。 | 负的外部延迟预算与负 slack 要分列，缺一个方向时先核对外设。 |
| 实现报告 | 从同一轮 Place & Route 的 Timing Analysis Report 记录角、setup/hold、最差端点与未覆盖对象。 | 比较前后两轮时，约束覆盖变少而裕量变正应追被排除的路径。 |

### 判断一次约束修正是否真正有效

从 P&R 后的路径报告读取发起及捕获时钟，把该路径与 SDC 中真正命中的对象对应。对按默认时钟分析的路径单独标记，比较修改前后同一对时钟、同一类检查和同一分析阶段。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
Select-String -LiteralPath $sdcFile -Pattern 'create_clock|create_generated_clock|set_input_delay|set_output_delay|set_false_path'
```

## 执行入口

- [check_timing_readback.py](scripts/check_timing_readback.py)：对单时钟约束及转录的布线后读数检查周期、覆盖和建立/保持裕量；不代替完整 STA。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_timing_readback.py <规格.json> <报告字段.json>
```

## 验收与停止条件

交付覆盖证据、最差路径及剩余未解释项；Fmax 或位流成功不单独证明时序收敛。

## 本技能示例

用 `$readable-verilog-gowin-timing-methodology-checks 检查当前 .gprj 工程的两组时钟和实现报告，指出未覆盖端点及最差路径的发起/捕获时钟。` 调用。具体输入、正反例和复现命令见[报告读回、时钟覆盖与负裕量反例](examples/workflows.md)。

## 官方文档依据

- [SUG940 设计时序约束用户指南](https://cdn.gowinsemi.com.cn/SUG940.pdf)
