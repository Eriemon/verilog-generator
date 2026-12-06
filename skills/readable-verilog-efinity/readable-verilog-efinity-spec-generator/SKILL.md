---
name: readable-verilog-efinity-spec-generator
description: Specify an Efinix Efinity design by tracing fabric ports, peripheral connections and clock requirements to the selected device and package.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · 设计规格编制与核对

从目标器件、外设配置与逻辑需求建立可核查的 Efinity 工程规格。

## 输入与适用范围

取得具体器件、板卡依据与验收目标，已有工程读取 XML 的 family、device、top_module 和活动流程。

## 工程操作

1. 分开记录 fabric 接口与外设资源，沿逻辑端口追到 Interface Designer 配置、管脚及电气属性；统一流程按项目实际输入核对。
2. 定义时钟源、各派生域、复位、流控和延迟，写明时序约束的来源。需要 IP 的地方记录功能/资源需求，保留尚待目录确认的参数。
3. 将每条需求关联到接口对照、周期验证、时序报告或板级观察。若器件或顶层与要求不同，先核对工程来源。

## 从 Efinity 数据流划定规格边界

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 目标识别 | 先读 device_info 与 design_info，分别记录器件、timing model 和 top_module。板卡示例可能共享顶层和工程名。 | 目标不一致时先确认工程根，不能用另一评估板的参数补缺。 |
| 硬件划分 | 按当前 flow 识别 fabric 顶层、Interface Designer 的外设接口和管脚；将外部时钟与内部生成时钟分别登记。 | 只有逻辑端口表时，板级引脚、电平和时序预算仍未验证。 |
| 验收 | 为各接口定义时钟、方向、位宽、复位、有效拍与吞吐；用逻辑对照、实现约束、上板测量分别证明对应要求。 | 规格字段检查不能证明外设 IP 已生成或板级设计已连通。 |

### 需求如何变成可执行检查

用项目 XML 确定器件与顶层，用 Interface Designer 的外设配置确认实际导出的边界信号。对于由硬块驱动的端口，规格需注明方向和时钟来源，否则只比对 RTL 端口名会遗漏板级行为。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
[xml]$p = Get-Content -Raw -LiteralPath $projectFile
$p.SelectNodes("//*[local-name()='device' or local-name()='top_module']") | ForEach-Object { $_.LocalName; $_.GetAttribute('name') }
```

## 执行入口

- [check_design_spec.py](scripts/check_design_spec.py)：单时钟规格字段检查；可选用 pyslang 核对给定顶层的正式端口。多时钟和板级约束须另外评审。
- [check_project_target.py](scripts/check_project_target.py)：从 Efinity XML 的命名空间读取器件和 fabric 顶层，核对目标身份。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_design_spec.py <规格.json> [RTL 源文件 ...]
```

## 验收与停止条件

交付目标身份、接口契约、时钟与约束及可执行的验收定义；字段通过只代表对应字段已核对。

## 本技能示例

用 `$readable-verilog-efinity-spec-generator 根据当前 Efinity 项目 XML、板卡引脚表与接口需求写规格，标出尚缺的复位极性、时钟频率和可验证的首笔事务。` 调用。具体输入、正反例和复现命令见[规格草案、目标对照与缺项反例](examples/workflows.md)。

## 官方文档依据

- [Efinity Software User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE)
