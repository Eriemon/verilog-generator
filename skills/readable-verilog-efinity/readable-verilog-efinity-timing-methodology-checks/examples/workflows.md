# Efinix Efinity · 报告读回、时钟覆盖与负裕量反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 调用与原生报告

- 调用示例：`$readable-verilog-efinity-timing-methodology-checks 核实 sys_clk 是否按 10 ns 分析，并分别报告最差 setup、hold 和未约束端点。`
- 取得同一工程的实现结果、有效 SDC 和工作角。把[报告脚本](../scripts/report_sta.tcl)复制到工程工作目录。在 Efinity 命令环境执行：

```shell
efx_run.py rom.xml --flow sta_tclsh --tcl_script report_sta.tcl
```

- Windows 启动程序是 `efx_run.bat`。脚本输出当前时序模型，运行 `report_clocks`、建立和保持两类 `report_timing_summary` ，并在当前控制台支持时执行 `check_timing`。保存控制台诊断与 `efinity_sta_reports` 中的三份报告。再次运行前保留原目录并使用新的输出位置或工作副本。
- 将 SDC 中的对象与实际端口、PLL 输出和接口时钟逐项配对。负裕量追到时钟、起止点和工作角；路径被例外排除时检查例外的对象范围。完整覆盖需要读取对应端点统计，缺失时记为未知。

通过 `sta_tclsh` 进入时序环境；报告命令、时序模型与约束解释分别以 CLI 和时序收敛指南为准。[Efinity CLI 用户指南](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-CLI) · [Efinity Timing Closure User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING)

## 确认 STA 读到合并后的约束

在会生成接口约束的自动化工程中，用户 SDC 和外设工具输出的 `outflow/<工程名>.pt.sdc` 可被合并成新的 SDC，再由工程 XML 的 `sdc_file` 引用。先核实最终引用和合并次序，检查主时钟是否重复、外设生成时钟是否缺失。接口约束生成失败时先修复该阶段，不能只用原始用户 SDC 判定收敛。

## 案例：同名工程换板，报告使用了另一个时序模型

先记录工程 device_info 中的 timing_model 和实际器件，再从本轮 STA 记录当前角。对照最终使用的合并 SDC，确认板级主时钟和接口生成时钟都出现且各自有端点。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
[xml]$p = Get-Content -Raw -LiteralPath edge_vision_soc.xml
$p.SelectNodes("//*[local-name()='timing_model' or local-name()='sdc_file']") | ForEach-Object { $_.LocalName; $_.GetAttribute('name') }
```

- **判断与复验**　例如两个项目都有 sys_clk 且 period 相同，仍须检查器件/角和最差路径的捕获寄存器。若末级资源位置不同，应分别验收各自的 setup 与 hold。
- **交付证据**　保留角、时钟、路径类型、端点数和报告文件；缺少角信息时不能宣称两次收敛结果可直接比较。

## 独立演练与验收

在本技能的 `examples` 运行 [Python 核对脚本](../scripts/check_timing_readback.py)。[SDC](clock.sdc) 只约束主时钟；[读回 JSON](timing-readback.json) 是教学数据。

```shell
python ../scripts/check_timing_readback.py design_spec.json timing-readback.json
```

- 示例有一个 10 ns 时钟，setup 为 +0.32 ns、hold 为 +0.08 ns，预期 `timing_fields_match: true`。把 hold 改为 `-0.08` 或把未约束端点数改为 1，脚本应非零退出，指出差异。
- 实际验收须交付原始报告与读数位置。多时钟、多工作角项目分域和工作角核对，包括跨域关系及 I/O 约束；这个单时钟演练只检查给定字段。
