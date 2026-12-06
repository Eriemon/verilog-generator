# Efinix Efinity · 定位并复验缺源或错误绑定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 调用与原生入口

- 调用示例：`$readable-verilog-efinity-rtl-elaboration-analysis 顶层能解析但展开时找不到 ROM 实例，请找出最先失败的文件和原因。`
- 准备工程 XML、实际 HDL 清单、包含目录、宏、生成的包装模块和本轮综合日志。在工程目录重放相同顶层和器件的综合阶段。已有失败日志时直接从日志分析。

```shell
efx_run.py rom.xml --flow map > map.log 2>&1
```

Windows 用 `efx_run.bat` 代替启动程序。先记录命令退出状态，再用本技能的 [index_diagnostics.py](../scripts/index_diagnostics.py) 读取 `map.log`。到报告指出的源码行查看实例和被引用模块。核对定义是否加入综合、IP 是否已生成，以及条件编译是否选中了另一个分支。索引脚本识别不到严重度时查看原始日志。

CLI 的 `map` 流程用于综合；HDL 支持及综合输入细节查 Synthesis User Guide。对齐源清单后，用原工程的同一阶段复验。[Efinity CLI 用户指南](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-CLI) · [Efinity Synthesis User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH)

## 在 XML 与仿真脚本之间查找绑定差异

找不到 RAM 或其他底层模块时，把 `design_file` 的相对文件名、仿真脚本中实际编译的文件与错误中的模块名三者并排核对。将工程目录和 testbench 目录作为各自的解析起点；同名文件在两套清单中可能位于不同层级。

## 案例：工程 XML 列出了 source.f，但其中的文件没有读入

在 EVSoC 工程中，design_file 既有直接的 HDL，也有 source/source.f；文件清单里继续引用 axi、cam 和 common 下的相对路径。先确认本轮前端如何解析 filelist 中的路径，而不是仅检查 XML 中的 .f 存在。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath source/source.f -Pattern 'common.*ram|axi.*interconnect'
```

- **判断与复验**　选一个报错的子实例，依次记录 filelist 本身、包含其声明的文件及活动顶层。若单独编译该文件成功而工程映射失败，优先查清单路径基准、宏和库名。
- **交付证据**　报告应指出哪一级引用断开，而不只写“找不到模块”。

## 独立复现一次缺源错误

在本技能 `examples` 目录中依次执行。第一条只传入[测试台](tb_registered_rom.sv)，预期失败；第二条索引真实编译错误。第三条只补回[模块定义](registered_rom.v)。

```shell
iverilog -g2012 -s tb_registered_rom -o missing.vvp tb_registered_rom.sv 2> elaborate.log
python ../scripts/index_diagnostics.py elaborate.log
iverilog -g2012 -s tb_registered_rom -o complete.vvp registered_rom.v tb_registered_rom.sv
```

- 预期索引中出现 `Unknown module type: registered_rom`，位置指向 `dut` 的实例声明。第三条应退出 0 并生成新的 `complete.vvp`。这一步验证绑定，未运行 testbench。
- 对真实工程，修正源集后用原 XML 再跑 `map`。交付原诊断、定义与实例位置、最小改动及新日志。核对本轮综合结束状态和映射输出后，才能报告厂商综合通过。
