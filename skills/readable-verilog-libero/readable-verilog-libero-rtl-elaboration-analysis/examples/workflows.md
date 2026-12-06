# Microchip Libero SoC · 定位并复验缺源或错误绑定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：导入了 top.v，但重建的工程没有顶层

按官方 Tcl 示例的顺序取证：import_files 只说明文件进入工程，build_design_hierarchy 负责更新层次，set_root 选择实际设计根。先读日志里最后执行成功的一项，再报缺的动作。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath libero.log -Pattern 'build_design_hierarchy|set_root|SYNTHESIZE|Error' -Context 1,1
```

- **判断与复验**　如果根是 SmartDesign 组件，继续查该组件的生成结果与下层实例的声明。若只有测试台里看得见定义，先核对综合输入和仿真输入是否混用，再复跑 SYNTHESIZE。
- **交付证据**　报告具体根、实例、定义文件、原始报错和重新读取的 tool state。

## 构造并定位一个缺源错误

从本技能 `examples` 目录运行。第一条故意只提供[测试台](tb_registered_rom.sv)，先保存 stderr 和退出码。第二条用 [Python 日志索引](../scripts/index_diagnostics.py)列出候选消息及原文行号。

```shell
iverilog -g2012 -s tb_registered_rom -o incomplete.vvp tb_registered_rom.sv 2> elaborate.log
python ../scripts/index_diagnostics.py elaborate.log
iverilog -g2012 -s tb_registered_rom -o complete.vvp registered_rom.v tb_registered_rom.sv
```

- 第一次应非零退出，并出现 `Unknown module type: registered_rom`。打开消息指向的 `dut` 例化处，对比编译清单与[模块定义](registered_rom.v)。第三条仅补回缺少的定义，应成功生成新的编译产物。
- 应用到工程日志时，保留第一条有独立原因的诊断、文件、行号和实际实例层次。若只看见“后端缺少网表”，向前追到生成该网表的阶段。修正后重跑相同顶层和器件。日志索引退出零只表示找到了候选消息。
