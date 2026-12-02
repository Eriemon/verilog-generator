---
name: readable-verilog-model
description: Build an independent cycle-level Python RTL model from confirmed behavior. Simulate targeted scenarios, diagnose specification conflicts, and freeze golden outputs for RTL comparison.
---

# 建立逐拍参考模型与 golden

## 实现模型

- 从确认版 spec 编写 `model/model.py`。每个采样点读取旧状态与输入，按优先级更新；按约定的沿前或沿后时刻输出。符号、截断、饱和和复位遵从规定位宽。
- 模型独立计算期望。每个场景单独启动一次；stdin 的 JSON 含 `spec` 和 `case`（id、inputs、可选参数），验收检查点由运行器保留。stdout 返回逐拍 JSON 数组，每拍列出全部可观察输出；调试信息写 stderr。

使能寄存器的沿后采样示例：

```python
import json
import sys

q = None
trace = []
for cycle in json.load(sys.stdin)["case"]["inputs"]:
    if cycle["reset"]:
        q = 0
    elif cycle["en"]:
        q = cycle["d"]
    trace.append({"q": q})
json.dump(trace, sys.stdout)
```

## 验证与退回

1. 运行 `python -m verilog_generator run-model --spec docs/spec/spec.json --model model/model.py --out-dir <新目录>`。所有场景的独立检查点通过后才写 golden。
2. 失配报告场景、拍号、端口、期望与实际。模型有误则修复；规格允许两种结果时返回 `{"spec_question":"触发输入、冲突与需决定的行为"}`，交 spec 讨论后重跑。
3. 完整流程由 dispatch 缓存。保留历史 golden；当前 RTL 验收使用与同版规格、模型绑定的轨迹。
