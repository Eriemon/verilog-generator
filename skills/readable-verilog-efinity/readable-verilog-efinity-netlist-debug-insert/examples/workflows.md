# Efinix Efinity · 实际探针配置与不匹配反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 调用与插入

- 调用示例：`$readable-verilog-efinity-netlist-debug-insert 在 clk 域捕获 q 的八位数据，addr 等于 2 时触发，要求保留 128 个采样点。`
- 在已有目标工程先运行 `efx_run.py rom.xml --flow map`（Windows 用 `efx_run.bat`）。从本轮综合日志核对顶层和结束状态。在 Debug Wizard 中选择 **Post-Map**，在实际网表中定位节点并核实采样域。信号被优化或没有可用时钟域时，记录未能选择的节点。
- 选择可用的 JTAG USER TAP、采样深度和探针类型。本例把 `q` 作为 Data Only，把 `addr` 作为 Trigger Only。核对目标时钟和设备支持的深度，启用 **Auto Instantiation**，完成向导并保存项目的 `debug_profile.wizard.json`。
- 重新打开生成的 profile 核对信号与角色。采集 8 位 × 128 点至少需要 1024 位数据存储，实际块数取工具资源报告。若请求含板上验证，重新编译带探针设计，核对资源、时序和生成位流。在已获准的硬件运行中选择匹配的 TAP 和 profile，在 Debugger 设置触发比较条件并记录采集结果。

Debugger Tutorial 的自动插入流程说明如何选择 Post-Map 信号、设置探针类型与 USER TAP、保存 profile 并重新编译。用 Debugger 核对启用的核和捕获条件。[Efinity Debugger Tutorial](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TUTORIALDBG)

## 从原生 profile 回读实际探针

对带 `debug_cores` 数组的向导 JSON，按核名和 `type` 找到目标逻辑分析核，核对 `auto_inserted`、`data_depth` 和 `probes` 中每个 `name`、`width`。保存的 `probe_type` 若是数字，用该工程 Debugger 的角色显示核实含义。`connections` 描述连线操作；触发比较值和实际波形还要从运行中的捕获设置读取。

## 案例：采到信号但它比预期触发位置错一拍

重开当次向导 profile，先核对 core 的 input_pipeline，再核对 data_depth、采集时钟和探针角色。样例中 input_pipeline 与 data_depth 是两个独立字段，4096 个存储点不能说明前端没有流水。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
$p = Get-Content -Raw -LiteralPath debug_profile.wizard.json | ConvertFrom-Json
$p.debug_cores | Select-Object name,data_depth,input_pipeline,auto_inserted
```

- **判断与复验**　若用的是另一份 profile，先核对核名、JTAG TAP 和位流的对应关系。只有 profile 一致时才对照 Debugger 中的触发位置、采样窗和已知信号的边沿；不要用猜测的固定拍数修正数据。
- **交付证据**　交付配置读回和实际波形两份证据，说明用于判断对齐的是哪个参考信号。

## 离线检查示例

在本技能 `examples` 目录运行。输入是[探针计划](probe-plan.json)和[教学读回](probe-readback.json)。实际工作时从保存的 profile、Debugger 触发设置和资源报告转录到同一格式，并保留原件；向导生成的原生 JSON 有自己的字段格式。

```shell
python ../scripts/check_probe_readback.py probe-plan.json probe-readback.json
```

- [核对脚本](../scripts/check_probe_readback.py)应报告 `probe_fields_match: true`。在副本里将采集位宽由 8 改为 7，或将可用存储块数改为 0，均应非零退出。
- 分别注明已保存 profile、已完成带核实现、已获得触发波形三项的实际状态。只有捕获数据能证明板上触发。

## 从向导 JSON 对照核与探针

从本技能目录运行，使用[教学字段片段](saved_core.json)。真实工程传入本轮 Debug Wizard 保存的 profile；应列出所选核的完整探针集合。

```shell
python scripts/check_wizard_core.py examples/saved_core.json --core sample_trace --depth 256 --probe valid=1 --probe payload=12
python scripts/check_wizard_core.py examples/saved_core.json --core sample_trace --depth 256 --probe valid=1 --probe payload=8
```

第一条应返回空的 `issues`；第二条应非零退出并指出宽度差异。检查仅覆盖自动插入标志、核类型、深度及探针集合。采样时钟、触发角色、工程启用状态和是否真正编入位流仍需在本轮实现中分别确认。[向导读回脚本](../scripts/check_wizard_core.py)
