# 紫光同创 PDS · 规格草案、目标对照与缺项反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 安装后验证

从此技能的安装目录打开 PowerShell。无需 PDS。随附 JSON 是下文两级寄存器的可运行规格。

```powershell
python scripts/check_spec.py examples/design_spec.json
```

应返回 `fields_checked`。

### 失败判定

在同一终端执行：

```powershell
$bad = Join-Path ([IO.Path]::GetTempPath()) ('pds-spec-' + [guid]::NewGuid().ToString('N'))
$spec = Get-Content -Raw examples/design_spec.json | ConvertFrom-Json
$spec.blocks[0].interfaces[0].width_bits = 0
$spec | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $bad -Encoding utf8
python scripts/check_spec.py $bad
```

应返回 `needs_review`，指出 `pipeline.clk` 位宽无效。

## 脚本调用与判定

在本子技能目录执行以下命令。用户工程在其他目录时，将文件参数换为实际路径。[check_spec.py](../scripts/check_spec.py)

```shell
python scripts/check_spec.py design_spec.json
```

读取规格中的器件、模块名、接口方向、位宽、时钟频率和待定项。`fields_checked` 表示这些字段通过检查。随后将每条功能需求对应到端口、拍序及可观察结果，按示例激励逐拍核对。只有两项检查均完成才交付定稿。

## 从需求提取字段

1. 用 `name`、`target_device`、`blocks`、`functional_contracts`、`global_constraints` 组织规格。在 `blocks[].interfaces` 写出时钟、数据输入和输出的名称、方向与宽度。器件未知时先给草稿，取得真实型号后再核验目标字段。
2. 对示例需求，100 MHz 对应 10 ns。上升沿 n 更新第一级；该沿后 q 对应上升沿 n−1 采样的 d。这里明确无复位，第一笔有效输入传出前允许 q 未知。板级管脚不属于此次 RTL 验证输入。
3. 将下面内容保存为 `design_spec.json`。跨模块连接用 `functional_contracts.connections` 记录，每条连接用 `source` 和 `destination` 指向实际的“模块名.端口名”。本例只有一个模块。

```json
{
  "name": "top",
  "target_device": "Logos PGL100H FBG900 -6",
  "blocks": [{
    "name": "pipeline",
    "description": "No reset. After rising edge n, q holds d sampled on rising edge n-1; initial output may be unknown.",
    "workload_type": "register_pipeline",
    "interfaces": [
      {"name": "clk", "protocol": "clock", "clock_mhz": 100, "width_bits": 1, "direction": "in", "scope": "top_level"},
      {"name": "d", "protocol": "signal", "width_bits": 1, "direction": "in", "scope": "top_level"},
      {"name": "q", "protocol": "signal", "width_bits": 1, "direction": "out", "scope": "top_level"}
    ]
  }],
  "functional_contracts": {"connections": []},
  "global_constraints": {
    "unresolved_requirements": []
  }
}
```

## 验证并交付

- 按拍检查需求：第一拍采样 1、第二拍采样 0，第二拍后 q 应为 1。交付文件和待定需求；可将该序列交给RTL 仿真。

## 从现有工程提取规格

- 优先读取 PDS 工程选择的器件、设计文件集和综合顶层。工程文件名与 HDL 模块名可以不同；在规格的 `name` 中写实际设计顶层。
- 若同一仓库含多个厂商目标，以当前 PDS 源集和有效 FDC 核对参数、宽度与时钟。另一个目标的同名模块只作线索，有差异的需求记入待定项。

## 案例：把“延迟一拍”写成可比较的采样表

现有规格是无复位的两级寄存器。假设在连续四个上升沿采到的 d 依次为 1、0、1、1，则这四个上升沿更新后的 q 依次为未知、1、0、1。规格应说明第一次采样只填充流水，之后的三拍才能逐项比较。

在本技能目录运行此例：

```shell
python scripts/check_spec.py examples/design_spec.json
```

- **判断与复验**　先核对脚本是否返回 fields_checked，再由读者检查采样表的起始拍和未知值处理。字段完整只能证明可进入规格评审，不能证明硬件已按该波形运行。
- **交付证据**　列出采样边沿、输入样本、预期输出、首个可比拍和仍待确认项。
