---
name: readable-verilog-model
description: Build an independent cycle-level Python RTL model from confirmed behavior. Simulate targeted scenarios, diagnose specification conflicts, and freeze golden outputs for RTL comparison.
---

# 运行参考模型并建立 golden

从已确认的规格编写项目自己的 `model/model.py`。每个采样点先读旧状态和输入，再按优先级计算并提交新状态，按规格约定的沿前或沿后时刻输出。为有符号算术、截断、饱和与复位使用规格给出的宽度和规则。模型独立实现外部可见行为，不能通过读取 DUT 仿真输出设定期望。

`run-model`对每个场景启动一次项目模型，stdin 是一个 JSON 对象：`spec` 为设计条款，`case` 含 `id`、`inputs` 和可选参数。模型从 stdin 读数据，stdout 输出 JSON 数组，每拍一项，列出全部可观察输出。调试输出写 stderr。模型不接收该场景的验收检查点。

例如使能寄存器可以用以下方式实现已确认的沿后采样：

```python
import json
import sys

stimulus = json.load(sys.stdin)["case"]["inputs"]
q = None
trace = []
for cycle in stimulus:
    if cycle["reset"]:
        q = 0
    elif cycle["en"]:
        q = cycle["d"]
    trace.append({"q": q})
json.dump(trace, sys.stdout)
```

独立运行：`python -m verilog_generator run-model --spec docs/spec/spec.json --model model/model.py --out-dir <新目录>`。每个场景的独立检查点通过后才写 golden。完整任务由总技能调度和缓存该结果。检查点不符时给出场景、拍号、端口、期望和实际。模型写错则修模型；若两种实现都符合当前措辞，输出 `{"spec_question":"具体冲突、触发输入及需要决定的行为"}`，交回规格讨论。用户决定后重跑受影响的场景。保留历史 golden 供比较，当前验收只取与这版规格和模型绑定的结果。
