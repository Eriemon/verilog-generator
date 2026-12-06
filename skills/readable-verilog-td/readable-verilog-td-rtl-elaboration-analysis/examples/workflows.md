# 安路 TD · 定位并复验缺源或错误绑定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 厂商工具入口

- 将[展开脚本](../scripts/elaborate_project.tcl)复制到工程目录。示例设当前工程名为 `rom.al`，顶层为 `registered_rom`。从本工程导出的 `import_device` 行读取实际数据库和封装，在 TD Tcl 会话中先设置 `td_database`、`td_package`，然后执行：

```tcl
set td_project rom.al
set td_top registered_rom
source elaborate_project.tcl
```

- 保存此次展开日志，核对实际顶层及报错源行；若数据库导入失败，应先处理器件环境，再判断 RTL。

TD 的工程命令和综合输入分别由 Tcl 命令手册与综合编码指南说明。本技能的展开脚本在活动 TD 会话中执行，数据库名及封装取自目标工程。[SWUG105 Tcl 命令手册入口](https://www.anlogic.com/Cn/Index/search/wd/SWUG105) · [SWUG106 综合与 HDL 编码指南入口](https://www.anlogic.com/Cn/Index/search/wd/SWUG106)

## 案例：磁盘能找到模块，TD 仍然报未定义

先检查 .al 使用哪种清单结构。PicoRV32 工程在 Source_Files/Verilog/File 逐项列出源文件，而不是所有工程都带 FileSets。以 .al 所在目录解析 ../ 与 al_ip/ 两类路径，再与本轮综合实际读取的文件比对。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
[xml]$p = Get-Content -Raw -LiteralPath RISC_V.al
$p.Project.Source_Files.Verilog.File | Where-Object { $_ -match 'rom|soc_mem' }
```

- **判断与复验**　若实例为 soc_mem，先检查活动清单是否读到了生成的 al_ip/soc_mem.v，然后核对其 module 声明。只有 .ipc 而没有可读包装时，回到生成阶段；定义已读但名字不同时，追上层实际例化名。
- **交付证据**　把第一次失败的展开动作和补齐文件后的同一动作并列，不能用另一次映射或布线结果替代。

## 故障演练：编译源集缺一个模块

1. 进入本技能的 `examples`，用 Icarus 只编译[自检台](tb_registered_rom.sv)。第一条命令预期非零。第二条读取真正的 stderr，输出候选诊断的行号和原文。

```shell
iverilog -g2012 -s tb_registered_rom -o incomplete.vvp tb_registered_rom.sv 2> elaborate.log
python ../scripts/index_diagnostics.py elaborate.log
```

2. 第一条独立诊断应含 `Unknown module type: registered_rom`。在该行指向的源文件中查 `dut` 的例化语句。将 `registered_rom` 与实际编译清单对照，能直接定位缺失文件。[日志索引脚本](../scripts/index_diagnostics.py)的退出 0 仅表示找到了候选诊断。
3. 补上[定义文件](registered_rom.v)并使用相同顶层重跑：

```shell
iverilog -g2012 -s tb_registered_rom -o complete.vvp registered_rom.v tb_registered_rom.sv
```

4. 这次编译应退出 0 并生成新的 `complete.vvp`。交付前保留原始消息、源码行、变更的源清单和复跑日志。用户给的是厂商综合错误时，必须再用原工程、同一器件和相同阶段确认；Icarus 演练只覆盖模块绑定。

## 从工程清单追到阶段脚本

若 `.al` 中使用 `FileSets`，按 `DesignFiles` 与 `ConstrainFiles` 找到本轮输入，再核对关联 `FileInfo` 的 `CompileOrder` 和实际日志。脚本进入综合运行目录后，相对路径以该目录为基准；端口定义明明存在却未被读入时，先检查路径解析和源集。
