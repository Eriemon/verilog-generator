# Efinix Efinity · 仿真命令、通过用例与首错复现

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 调用与原生入口

- 调用示例：`$readable-verilog-efinity-simulate-rtl 在工程中运行同步 ROM 的 testbench，定位第一个读数错误。`
- 准备有效的工程 XML、设计源、testbench 顶层及厂商 IP 的仿真模型。进入已初始化 Efinity 环境的工程根目录。以下假设工程为 `rom.xml`，testbench 文件在当前目录，模块名为 `tb_registered_rom`。

```shell
efx_run.py rom.xml --flow rtlsim --tb tb_registered_rom.sv --tb_top tb_registered_rom
```

- Windows 使用 `efx_run.bat` 和相同参数。对显式要求统一网表流程的原工程，沿用该工程的流程参数。测试台与设计顶层分别核对；检查本次日志实际选中的模拟器、源文件和顶层。
- 编译错误先查第一条源文件诊断，找不到原语则查模型与逻辑库。只有实际进入仿真后，才按预期读取拍解释数据失配。

CLI 用户指南区分 `rtlsim`、`mapsim` 和 `pnrsim`，并说明 `--tb` 和 `--tb_top`。本例使用 RTL 功能仿真，日志中应能确认选中的测试顶层。[Efinity Command-Line Interface User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-CLI)

## 复现仿真专用宏和观察范围

对于带 ModelSim `.do` 的工程，先检查每条 `vlog` 用了哪些宏。例如仅对部分源定义 `RTL_SIM` 会改变被编译的分支；要用相同宏集才能比较两次波形。记录 `vsim` 加载的实际 testbench 顶层及时间分辨率。模块自检台和整机 testbench 各自给出终止判据。

## 案例：纯 RTL 与含 IP 的仿真出现不同的第一拍

首先比对 testbench 使用的复位释放拍、宏和时间单位，再比对 DUT 是行为参考、生成的 IP 模型还是综合网表。把两次启动时选中的 --tb 与 --tb_top 留在日志中。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath simulation.log -Pattern 'testbench|RTL_SIM|ROM_FAIL|ROM_PASS|SDF' -Context 1,1
```

- **判断与复验**　若第一个有效字晚一拍，比较输出寄存器配置和观察时刻；若始终为 X，查初始化数据的解析目录和模型的锁定/复位条件。用相同输入在两个模型上复跑，并定位第一个分叉边沿。
- **交付证据**　证据至少给出模型名、第一处分叉的期望/实测数据与选用的时序条件。

## 运行自带示例

- 单独复制本技能，在 `examples` 中执行。需要 Python 与 PATH 上的 Icarus。[运行脚本](../scripts/run_simulation.py)分两步调用编译器和运行时，检查退出码、超时及整行终止标志。

```shell
python ../scripts/run_simulation.py --top tb_registered_rom --pass-line "ROM_PASS words=4 holds=3" registered_rom.v tb_registered_rom.sv
```

- [自检台](tb_registered_rom.sv)验证四个地址的读数和三次边沿间保持。预期退出 0 并出现 `ROM_PASS words=4 holds=3`。只在副本中把[地址 1 的数据](registered_rom.v)从 A5 改成 A4，预期退出非零，首错应指向地址 1。
- 记录复现命令、首错或终止行、实际运行阶段。验收厂商工程时，从该次 `rtlsim` 的日志确认自检台确实到达同一终止条件。
