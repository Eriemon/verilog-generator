# 中科亿海微 eLinx · 定位并复验缺源或错误绑定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 厂商工具入口

- 将本技能的 `scripts/run_synthesis.py` 复制到工程运行目录，取得工程实际使用的综合 Tcl，在新副本运行[综合驱动](../scripts/run_synthesis.py)。示例中工程脚本为 `synth.tcl`，其声明输出为 `rom.vqm`：

```shell
python run_synthesis.py synth.tcl rom.vqm --log synth.log
```

- 脚本调用 `eLinx_synthesis -Q -c`，保留原始输出。若工程指定另一程序位置，使用 `--tool`。仅在本工程使用该接口时调用。找不到新网表时先读 `synth.log` 的第一条综合错误。

官方说明覆盖 RTL 综合至码流生成并支持 Tcl 流程控制。本技能中的可执行文件参数和 VQM 交付点来自具体工程，使用前核对工程 Tcl 和工具帮助。[亿灵思官方产品说明](https://www.ehiway.cn/pro/PMcAtVVDUh.html)

## 案例：分别识别库、VQM 与测试台三个首错

保存生成 VQM 的综合日志；门级复现按库、VQM、testbench 划出编译边界。如果错误出现在 vlog_libs 阶段，下一步找缺失的原语模型；vlog_vqm 阶段报错则查实际网表及网表引用。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath vlog_libs.log,vlog_vqm.log,vlog_tb.log -Pattern 'Error|Fatal' | Select-Object Path,LineNumber,Line
```

- **判断与复验**　只有前两步成功才检查父实例与 testbench 端口。保留制造网表的顶层，以及消费者实际展开的仿真顶层；二者本就可以不同。
- **交付证据**　返回首次失败阶段、诊断原文、相关文件和下次只需重跑的最小范围。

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

## 按产物定位失败的层次

在以 `.vqm` 连接综合和实现的工程中，先核对综合网表是否来自本轮，随后查看它引用的原语与初始化文件。原语在门级仿真时无法绑定属于模型或库问题；源模块未读入导致综合阶段没有网表则应回查 RTL 清单。报告上标出实际失败的是哪一段。
