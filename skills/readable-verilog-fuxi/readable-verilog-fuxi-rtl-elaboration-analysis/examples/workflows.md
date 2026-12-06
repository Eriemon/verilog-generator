# 京微齐力 Fuxi · 定位并复验缺源或错误绑定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：HPR 清单完整，顶层仍绑定了错误的 PLL 模块

先用 HPR 的 topModule 与日志的实际展开顶层对照，再逐项核查 files/file。若顶层实例有 clkout1 而当前包装只有 clkout0，查父实例用的是哪份 PLL 包装及生成配置。

在本技能目录运行，工程输入替换为本轮文件的路径：

```shell
python scripts/check_project_inputs.py project.hpr
```

- **判断与复验**　若硬原语或 pll_detector 缺失，只补齐它所在的那一层，再重跑同顶层的综合。仅在另一个模拟器中成功编译行为替身，不能消除原生工具的未绑定诊断。
- **交付证据**　返回第一条错误、父实例、正式端口表以及活动源清单中的对应路径。

## 构造并定位一个缺源错误

从本技能 `examples` 目录运行。第一条故意只提供[测试台](tb_registered_rom.sv)，先保存 stderr 和退出码。第二条用 [Python 日志索引](../scripts/index_diagnostics.py)列出候选消息及原文行号。

```shell
iverilog -g2012 -s tb_registered_rom -o incomplete.vvp tb_registered_rom.sv 2> elaborate.log
python ../scripts/index_diagnostics.py elaborate.log
iverilog -g2012 -s tb_registered_rom -o complete.vvp registered_rom.v tb_registered_rom.sv
```

- 第一次应非零退出，并出现 `Unknown module type: registered_rom`。打开消息指向的 `dut` 例化处，对比编译清单与[模块定义](registered_rom.v)。第三条仅补回缺少的定义，应成功生成新的编译产物。
- 应用到工程日志时，保留第一条有独立原因的诊断、文件、行号和实际实例层次。若只看见“后端缺少网表”，向前追到生成该网表的阶段。修正后重跑相同顶层和器件。日志索引退出零只表示找到了候选消息。
