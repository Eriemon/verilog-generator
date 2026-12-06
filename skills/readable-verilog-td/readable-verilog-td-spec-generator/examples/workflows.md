# 安路 TD · 规格草案、目标对照与缺项反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：工程名与 RTL 顶层不同

先写出候选组合：设计文件名取自工程 Name，板卡料号取自 HardWare/Device，待实现的 HDL 则从 TOP_MODULE/MODULE 读取。PicoRV32 的 .al 中 Name 为 RISC_V，MODULE 为 hx8kdemo；用工程名去查 Verilog 声明会误判缺少顶层。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
[xml]$p = Get-Content -Raw -LiteralPath RISC_V.al
$p.Project | Select-Object Name, @{n='Device';e={$_.HardWare.Device}}, @{n='Top';e={$_.TOP_MODULE.MODULE}}
```

- **判断与复验**　在需求表中为 ADC 端口、顶层实际端口和外部器件引脚各留一列。若顶层已找到但某约束对不上，保留实际对象名，先解决绑定再确认板级规格。
- **交付证据**　交付时分别写明项目标识、型号、逻辑顶层和未映射的引脚。

## 可运行示例：从读数要求到 RTL 接口

- 输入来自`examples`中的 `design_spec.json` 和 `registered_rom.v`。要求为上升沿读取 4 个字，地址宽 2 位、输出宽 8 位，周期 10 ns。板级部署时另附器件、封装、时钟来源及管脚依据。
- 使用 [check_design_spec.py](../scripts/check_design_spec.py)。按下列命令读取实际顶层端口并逐项对比。仅有自然语言需求时，按示例 JSON 写出草案，并在 `open_questions` 列出待决项。第一条命令检查草案本身，第二条增加实际 RTL 端口比对。

```shell
python ../scripts/check_design_spec.py design_spec.json
python ../scripts/check_design_spec.py design_spec.json registered_rom.v
```

| 核对项 | 预期与处置 |
|---|---|
| 完整示例 | 退出 0，返回 `spec_ok: true` 和空的 `issues`；只有第二条命令会报告 `rtl_checked: true`。再从自检台核对列出的读数和边沿。 |
| 负例 | 在工作副本中将规格内 `q.bits` 从 8 改为 7。重跑应返回非零，差异同时显示 7 与真实的 8。 |
| 缺板级事实 | 将缺项写入 `open_questions` 并保留原始需求；实际部署的器件或时钟依据补齐前不签收板级规格。 |

## 核对芯片、封装和接口三者的对应关系

一个板级工程把振荡器端口写入 ADC，把周期写入单独的 SDC。整理规格时，把同一顶层端口在 RTL、物理管脚表、时钟约束里的名字并列记录。将电平、上下拉和按键有效极性分别取自原理图与工程，不能从端口名推出。
