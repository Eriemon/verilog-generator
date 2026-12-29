---
name: readable-verilog-model
description: Build an independent cycle-level Python RTL model from confirmed behavior. Simulate targeted scenarios, diagnose specification conflicts, and freeze golden outputs for RTL comparison.
metadata:
  version: "v1.0.6"
---

# 建立逐拍参考模型与 golden

## 实现模型

独立模型通过后由[总调度](../readable-verilog-generator/SKILL.md)询问是否搜索精度和量化位宽。仅在明确选择后，按当前模型提供有效数值样本、符号、小数位与完整合法范围，保持基准模型、检查点和 golden 不变。采用候选前核对联合输出误差，交规格重新确认。

- 从确认版 spec 编写 `model/model.py`。每个采样点读取旧状态与输入，按优先级更新；按约定的沿前或沿后时刻输出。符号、截断、饱和和复位遵从规定位宽。
- 模型独立计算期望。每个场景单独启动一次；stdin 的 JSON 含 `spec` 和 `case`（id、inputs、可选参数），验收检查点由运行器保留。stdout 返回逐拍 JSON 数组，每拍列出全部可观察输出；调试信息写 stderr。

## 沿后采样的 Python 示例

本例约定首拍复位，每拍先更新寄存器，再记录沿后可见的 `q`。使能为低时保留上一拍的值。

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

运行器只接受已登记且由用户批准的当前规格。不得为了匹配模型改写已确认示例的复位、激励或期望。规格有歧义时先报告反例、旧值和建议，等待用户决定；获准变更后回到 dispatch 重新审阅。

1. 运行 `python -m verilog_generator run-model --spec docs/spec/spec.json --model model/model.py --out-dir <新目录>`。所有场景的独立检查点通过后才写 golden。
2. 失配报告场景、拍号、端口、期望与实际。模型有误则修复；规格允许两种结果时返回 `{"spec_question":"触发输入、冲突与需决定的行为"}`，交[规格](../readable-verilog-spec/SKILL.md)确认后重跑。
3. 需要缓存时，在 spec 顶层用 `model_dependencies` 列出模型目录内全部数据和辅助模块（如 `["coeffs.json"]`）；确定为单文件、仅依赖 stdin 的模型填 `[]`。动态输入、随机性或依赖不明时省略该字段，每轮重算。保留历史轨迹。新设计将同版 golden 交[RTL 实现](../readable-verilog-rtl-implement/SKILL.md)作为行为基线；已有 DUT 需要对拍时交[验证](../readable-verilog-verify/SKILL.md)作逐拍比较。
