# 准备精度输入

`search.py` 和 `replay.py` 是调度器加载的库。仅在获得 `prepare_precision` 后使用。输入文件为 UTF-8 JSON。以下两种方式二选一。

## 逐信号定点搜索

以此例替换 `next_action.path` 的内容，摘要必须取自同一动作。

```json
{
  "golden_sha256": "<当前摘要>",
  "signals": [
    {"name":"acc","signed":true,"width":16,"fraction":8,"min":-4,"max":"3.75","max_abs_error":"1/32","samples":[-4,"0.5","3.75"]},
    {"name":"result","signed":true,"width":8,"fraction":2,"min":-32,"max":"31.75","max_abs_error":0,"output":"o_data","encoding":"bits"}
  ]
}
```

- `width` 含符号位。上下界取设计推导的全范围，不能用采样极值替代。误差用实际数值单位，无损填 0。
- `samples` 为同版模型给出的内部数值，保留其场景和拍号来源。`output` 指向 golden 的数据输出。两者只能选一个。
- `encoding` 默认 `integer`，即数学整数码。`bits` 接收原宽度的二进制串或无符号位模式，按 signed 解释补码。再除以 $2^{fraction}$。
- 仅按已确认规格的 `valid_when` 排除已知无效拍，显式检查点仍保留。遇到未定义的有效值先核对模型。
- 搜索小数位 0 至原值，舍入到最近值、中点取偶。逐信号选择不溢出且全网格最大误差合格的最窄格式。同宽优先误差更小者。多级误差须另做整机回放。

## 候选模型回放

复用现有模型算法，在工程的模型测试入口调用下列模板。每个场景重置候选模型，处理复位、空拍、背压与状态更新。传给 `simulate` 的 case 已移除预期检查点。适配函数自行定义内部截位、饱和、反馈和量化位置。

```python
import json
from pathlib import Path
from verilog_generator.precision.replay import collect

def prepare(action, spec_path, simulate):
    variants = [
        {"name": "baseline", "widths": {"product": 32, "acc": 32}},
        {"name": "narrow", "widths": {"product": 24, "acc": 28}},
    ]
    request = {
        "golden_sha256": action["golden_sha256"],
        "limits": {"o_data": 1},
        "candidates": collect(spec_path, variants, simulate),
    }
    Path(action["path"]).write_text(json.dumps(request), encoding="utf-8")
```

1. 将示例信号、候选和误差限换成当前工程值。用 `prepare(next_action, spec_path, simulate)` 生成输入。调用方须使用能导入套件的工程解释器。
2. `simulate(case, variant)` 每拍返回一个输出字典，键集合与 golden 一致。可传入额外模型参数。不同算法用实际模型或仿真结果，不允许从 golden 伪造候选。C++ 等模型也可直接生成同形 JSON。每个候选含 name、widths 和 trace，轨迹每行含 case、cycle、outputs。
3. 所有候选使用同一输出编码。`limits` 按输出码值指定非负最大绝对误差，未列出的端口逐拍精确比较。控制信号、有效位和握手不得放宽。有效拍的未知数值会阻止分析。
4. 执行总调度返回的 `resume_after_work`。报告按场景和拍号逐一核对输出，给出最大误差、有效样本数和首次超限位置。只在通过的候选中按同名寄存字位宽之和择小。无合格候选时 `best` 为 null。
5. 存储位数按每个信号一个字计算，不能推断实际 LUT、DSP 或时序。样本合格不能证明全范围等价。改变接口、时序或数值行为须重新确认规格。
