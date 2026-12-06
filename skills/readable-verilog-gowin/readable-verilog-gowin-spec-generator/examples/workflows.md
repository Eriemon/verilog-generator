# 高云 Gowin EDA · 规格草案、目标对照与缺项反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：同一根 PSRAM 数据线有两个时序方向

把双向 PSRAM_SIO 的驱动阶段写入接口表：写周期由 FPGA 驱动，读周期由外设驱动，换向期间给出高阻和有效窗要求。为每个方向分别记录相对于哪个时钟的最小和最大延迟。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath nano.sdc -Pattern 'PSRAM_SIO\[0\]' | ForEach-Object Line
```

- **判断与复验**　Sipeed 的 nano.sdc 对同一数据位同时给出 input_delay 与 output_delay。先从板上器件数据手册和连线获得数值，再核对约束是否覆盖所有位；不能只按 HDL 的 inout 声明认定时序完整。
- **交付证据**　规格验收需能回答何时允许双方切换方向、有效数据在哪个边沿被采样。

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

## 识别开发板的复用管脚

对于占用配置复用脚的设计，把板卡、管脚、Bank 电压、信号极性和工程选项列在同一张表。部分板级例程显式启用 `-use_sspi_as_gpio` 或 `-use_done_as_gpio`。只有原理图及实际设计需要将相应管脚用作 GPIO 时，才继承该设置。
