---
name: readable-verilog-branch-simplify
description: Use when simplifying Verilog case items, redundant if/else arms or priority chains to reduce branch count, mux depth or logic area while preserving observable behavior.
metadata:
  version: "v1.0.0"
---

# 分支化简

从待优化的 `always` 块列出按源码顺序执行的条件、写入对象和未命中时的行为。计数时分别记录 `case` 分支体数和 `if` 判定数。若多个标签共享一个分支体，仍须匹配所有标签。

| 源码特征 | 可尝试的改写 | 成立条件 |
|---|---|---|
| 普通 `case` 中多个标签执行相同操作 | 合并标签，如 `2'd0, 2'd2: q <= d;` | 各分支赋值对象、右值、执行顺序和副作用一致。保留首个匹配项与原 `default` 行为。 |
| 相邻的 `if (a) S; else if (b) S; else T;` | 用逻辑或合并条件，共用分支体 `S` | 两个条件求值无副作用，分支体相同。若中间隔着不同操作，先证明重排后各输入仍命中原操作。 |
| 一个分支和缺省路径相同，或前面的条件已覆盖后项 | 删除冗余分支 | 检查删除后实际落到哪一项。记录覆盖关系，含 X/Z、重叠标签、无赋值保持和非法状态恢复。 |

表中相邻分支可写为 `if (a || b) S; else T;`。

例如，`if (a) q <= d; else if (busy) q <= old_q; else if (b) q <= d;` 中，`busy=b=1` 且 `a=0` 时选中 `old_q`。直接将 `a || b` 提到首项会改变优先级。连续独立的 `if` 还可能在同一拍写同一寄存器，须核对最后生效的赋值。保留部分位写入、阻塞赋值的数据依赖和时序控制。

保留普通 `case` 的精确四态匹配。遇到 `casez`、`casex` 或综合指示时，检查通配位和重叠项的原始顺序。不要为合并标签引入通配匹配、全覆盖假设，或给保持路径补零。

用原块和候选块比较每个可观察写入及其周期，覆盖各标签、重叠条件、缺省、无匹配和 X/Z。小选择域可穷举。依赖可达状态时，记录复位基例、所有后继赋值和生效条件的证明；缺少依据则保留原块。需要缩减判断位数时见[比较判断优化](../readable-verilog-compare-optimize/SKILL.md)。

交付改写位置、前后分支数、适用前提和等价证据。若目标是面积或时序，用同一器件或工艺库、约束和工具设置比较 LUT/单元面积及相关路径延迟或裕量。分支数减少可单独报告；没有映射或时序数据时把硬件收益记为未测。
