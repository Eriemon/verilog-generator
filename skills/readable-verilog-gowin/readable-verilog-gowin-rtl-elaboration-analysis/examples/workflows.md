# 高云 Gowin EDA · 定位并复验缺源或错误绑定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 厂商工具入口

- 复制[综合脚本](../scripts/synthesize_project.tcl)到工程目录。对于名为 `rom.gprj` 的已有工程，可在 Gowin Tcl 控制台运行：

```tcl
set ::env(GOWIN_PROJECT) rom.gprj
source synthesize_project.tcl
```

- 批处理也可先在操作系统设置 `GOWIN_PROJECT`，再执行 `gw_sh synthesize_project.tcl`。定位当前综合日志中的首条独立错误，之后的布局布线信息另行归档。

按消息编号检索 SUG937，再对照实际使用的综合器及 HDL 文件。GowinSynthesis 接受的 HDL 和综合选项见 SUG550。[SUG937 软件用户消息帮助](https://cdn.gowinsemi.com.cn/SUG937.pdf) · [SUG550 GowinSynthesis 用户指南](https://cdn.gowinsemi.com.cn/SUG550.pdf)

## 复现“文件在目录中，活动工程未采用”

[教学 GPRJ](active_set.gprj)列出启用的 `registered_rom.v` 和停用的 `old_rom.v`。从技能目录执行：

```shell
python scripts/check_active_sources.py examples/active_set.gprj --require registered_rom.v
python scripts/check_active_sources.py examples/active_set.gprj --require old_rom.v
```

第一条要求源条目启用且所有启用文件存在。第二条会将旧模块列入 `disabled`，并以 `required_enabled: false` 退出失败。若在清单副本中把旧模块也改为启用但未提供文件，再查 `missing`，即可区分“被停用”和“启用但缺件”。这两类根因不能用同一条“复制全部 .v”处理。[清单检查脚本](../scripts/check_active_sources.py)

字段依据来自 `sipeed/Tang-Nano-examples` 提交 `b4f628a` 的 `nano/nano.gprj`。该工程把 PLL 包装和 FIFO 包装分别列为文件，测试时使用缩小的自建清单。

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

Sipeed 的 Tang Nano 工程对每个 `File` 分别保存 `path`、`type` 和 `enable`。排查 PLL 或 FIFO 找不到定义时，对照活动工程与 Tcl 清单逐项检查这三个字段，包括引用的生成包装文件。仅在磁盘目录看到文件，无法确定它已被启用。 可在 `sipeed/Tang-Nano-examples`（`b4f628a`） 的 `nano/nano.gprj` 核对。

## 检查 Tcl 清单中遗漏的头文件

即使工程根目录含 `top.v`，顶层下的编码器、子模块和 `.vh` 也可能来自不同目录。逐条检查本轮 `add_file`、`-include_path`、`-top_module` 和综合器实际打开的文件。缺宏与找不到模块是两个诊断，优先消除最先出现的解析错误再重新展开。
