---
name: readable-verilog-debug
description: Locate Verilog simulation and synthesis faults from logs, waveforms, mismatched cycles or signals. Trace the direct RTL site through elaborated instances, actual port connections and upstream data or control drivers.
---

# 仿真与综合故障定位

先取得失败阶段、工具原文、顶层和实际源清单。仿真还要失败场景、采样沿、期望与实际；综合要器件、参数、约束及首条具体诊断。优先使用已有日志。仅当需要区分候选且环境可用时，在临时目录按原参数复现。

**从现场开始。** 区分报错行、TB 观察行和 DUT 驱动行。波形从首次分歧往前找最后一个一致采样点。记录实例全路径、信号、位段及当拍的使能、时钟和复位。综合先读首条可操作的 warning/error，核对文件名和行号；汇总性的“父模块综合失败”不能直接作为父模块代码有错的依据。

**反向定位。** 用 `diagnose`展开实际顶层。看 `direct` 的赋值和条件，再沿 `parents` 的子端口 → 父实例实参 → 父层驱动追查。`upstream` 列出中间依赖；顶层输入和脚本未找到驱动的对象留在 `boundaries`。检查参数覆盖、切片、位宽、符号、反相、未连口与时钟域。多实例结果有歧义时，从波形或工具层次取得实例名后重跑。

```powershell
& $py -m verilog_generator diagnose @sources --stage synthesis --top $dutTop --log $synthLog
& $py -m verilog_generator diagnose @sources $tb --stage simulation --top $tbTop --message $failure --signal $instanceSignal
```

源清单需要时重复传 `-I`。只看某模块定义用 `--module`；上游深度默认 8，可传 `--max-depth`。`location_only` 也可能返回 passed=true，表示已绑定源码位置；根因仍需结合驱动及失败现场判断。该状态可列父层调用位置，`caller_context` 仅证明实例化关系。`ambiguous` 表示多个候选，`unresolved` 表示缺少可绑定现场。宏定义、厂商 IP、综合网表重命名或时序路径需要对应的编译设置、源映射或报告再判断。位选、条件分支和时序驱动的追踪列出静态候选，需用失败拍或综合诊断筛选。

**交付定位结果。** 按“问题和触发条件 → 直接代码位置 → 潜在父节点代码位置 → 判别证据”写。给出路径、行号、实际表达式，以及何种波形或报告能排除候选。依据[常见问题表](references/faults.md)选择最小验证。已证实 RTL 问题交 edit，TB 或采样问题交 verify，模型错误交 model，规格冲突交 spec 重新确认。定位阶段保持 RTL 原样。
