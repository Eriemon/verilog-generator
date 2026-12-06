# 紫光同创 PDS · 报告读回、时钟覆盖与负裕量反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 安装后验证

从此技能的安装目录打开 PowerShell。准备 `$env:PDS_ROOT` 和有效许可。随附八位计数器用寄存器反馈形成可分析的内部路径。

```powershell
$work = Join-Path ([IO.Path]::GetTempPath()) ('pds-timing-' + [guid]::NewGuid().ToString('N'))
Copy-Item -LiteralPath examples/counter -Destination $work -Recurse
$pds = Join-Path $env:PDS_ROOT 'bin/pds_shell.exe'
Push-Location $work
try { & $pds -file timing.tcl *> flow.log } finally { Pop-Location }
if (!(Test-Path "$work/report_timing/top.rtr")) { Get-Content "$work/flow.log" -Tail 20; throw '未生成布线后时序报告' }
python scripts/check_timing.py "$work/report_timing/top.rtr" --clock clk --period 10
```

应返回实际周期和各分析角的 setup/hold 端点数与裕量。`worst_reported_paths` 列出详细报告中同一时钟发射和捕获的最差起终引脚；仅有汇总表时该列表为空。`clock_pair_met` 表示该时钟对达标；若工具实际报告违例，保留违例数据。

### 失败判定

在同一终端执行：

```powershell
python scripts/check_timing.py "$work/report_timing/top.rtr" --clock clk --period 5
```

应返回 `insufficient` 并列出期望的 5 ns 和报告读到的 10 ns。

## 脚本调用与判定

在本子技能目录执行以下命令。用户工程在其他目录时，将文件参数换为实际路径。[check_timing.py](../scripts/check_timing.py)

```shell
python scripts/check_timing.py report_timing/top.rtr --clock clk --period 10
```

脚本核对指定时钟周期（ns），读取 RTR 中该时钟自发自收的 setup/hold 表。负裕量、负总裕量或失败端点返回 `violation`；时钟不匹配、分析角缺表或没有有效端点返回 `insufficient`。`clock_pair_met` 仅适用于报告中该时钟对的有效路径。再按下表独立审查 I/O、跨时钟域、例外和未约束路径；修正后使用同器件、同分析角的报告复查。

## 取得报告

1. 有报告时直接打开对应阶段的 `.rtr` 和生效 FDC。需要复现时，可先按本技能的计数器工程建好 `top.pds`。在工程目录的系统终端执行：

```shell
pds_shell -project top.pds -run report_timing
```

2. 在 PowerShell 中找到本轮报告并展开关键表头。用文件时间、报告中的器件/顶层和阶段日志排除旧副本。

```powershell
Get-ChildItem -Recurse -Filter *.rtr | Select-Object FullName,LastWriteTime
Select-String -Path report_timing/top.rtr -Pattern 'Clock Summary','Setup Summary','Hold Summary','Unconstrained' -Context 0,8
```

## 分项检查与修正

| 看到什么 | 具体操作 | 修正后怎样验证 |
|---|---|---|
| Clock Summary 缺少输入时钟 | 在当前约束编辑器确认 `get_ports {clk}` 命中顶层输入。在生效的 FDC 加入下面这条主时钟约束。 | 重跑报告，确认 clk 的周期为 10 ns 且存在时钟负载。 |
| 某接口没有有效路径 | 核对其参考时钟、驱动/采样边沿和外部延迟预算，检查输入输出延迟对象是否为空。 | 确认目标端点出现；保留仍未约束的端口清单。 |
| setup 或 hold 裕量为负 | 记下分析角、时钟对及起终点，在已打开的 TA 或对应布局布线 DW 查询该路径。 | 对照要求和到达时间，区分逻辑、连线和时钟偏差；用相同角和约束比较修复前后。 |

```tcl
create_clock -name clk -period 10 [get_ports {clk}]
```

在报告中复制起、终引脚的完整名字，分别赋给 Tcl 变量 `start_pin`、`end_pin`。在该阶段的时序组件执行：

```tcl
get_pins $start_pin
get_pins $end_pin
report_path_timing -from [get_pins $start_pin] -to [get_pins $end_pin]
```

## 找到本轮的报告

- 从工程配置取综合顶层，从本轮日志定位 Report Timing 的输出目录。报告的文件名可能跟随 HDL 顶层，而工程文件沿用项目名；排除 `bak/` 和历史日志中的同名报告。
- 比较两份报告前先核对顶层、器件、约束、阶段和分析角，再比裕量。汇总表有端点但没有对应详细路径时，可以给出数值，不能据此填造起终引脚。

## 案例：一个时钟名出现在报告里，但检查的是跨域路径

先按角读 Setup/Hold Summary 的起始与目的时钟列，而非全文搜索时钟名。再到详细路径核对发起/捕获边沿；两侧名字不一致的路径不能作为同域检查的覆盖样本。

在本技能目录运行，工程输入替换为本轮文件的路径：

```shell
python scripts/check_timing.py routed.rtr --clock cpu63 --period 15.873
```

- **判断与复验**　在含音频和 CPU 时钟的公开工程中，部分例外显式限于 hold。检查该方向的 setup 是否仍须满足，再判断报告缺行的原因。保留负裕量路径的起点、终点及报告完成行。
- **交付证据**　汇总时区分缺少某角、缺少同域端点和存在负裕量三种情况；它们需要不同的后续动作。
