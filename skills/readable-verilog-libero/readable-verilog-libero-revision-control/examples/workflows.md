# Microchip Libero SoC · 独立重建及缺件、差异判定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：Tcl 重放成功，时序报告却来自旧工程

拆开顶层 Tcl 的 source 依赖：官方示例分别加载 parameters.tcl、common.tcl，再导入 HDL/SDC、选择根和运行各阶段。将外部导入文件与工程内复制件分别标注，确保重建使用的是受控内容。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath libero.tcl -Pattern '^\s*source |organize_tool_files|configure_tool|run_tool|save_log' -Context 0,1
```

- **判断与复验**　先确认新工作目录、工具关联和报告路径。若 VERIFYTIMING 使用 CSV，分别检查 max 与 min 对应文件；旧结果的一侧不能和新结果的另一侧拼成一次验收。
- **交付证据**　最终对照器件/封装/速度级、设计根、参与时序的约束、最后完成的 tool state 和该轮产物。

## 在两份工作目录中验证

1. 收集顶层、器件、策略、工具入口、相对路径基准、源文件顺序、约束、IP 配置与初始化数据。对无法从源码生成的网表注明来源和使用阶段。只从这些输入恢复工程。
2. 演练时在本技能的 `examples` 目录下建立空的 `baseline` 和 `rebuilt`。分别复制 `registered_rom.v`、`tb_registered_rom.sv` 和 `clock.sdc`，从各自目录独立运行：

```shell
iverilog -g2012 -s tb_registered_rom -o rom.vvp registered_rom.v tb_registered_rom.sv
vvp rom.vvp > simulation.txt
```

3. 核对两次状态和终止行 `ROM_PASS words=4 holds=3`。返回 `examples`，用[清单](rebuild-files.json)和[比较脚本](../scripts/compare_rebuild.py)逐项比较：

```shell
python ../scripts/compare_rebuild.py rebuild-files.json baseline rebuilt
```

4. 输出应为 `files_match: true`，并列出每个受控输入和确定性结果的摘要。删除一份输出时应报告缺件。真实工程另比对实际器件、顶层、约束覆盖、资源与时序；时间戳或种子引起的字节差异应单列。

## 按目标阶段复现

LIBERO_PROJECT 指向恢复出的 .prjx。LIBERO_REBUILD_STAGE 可取 SYNTHESIZE、PLACEROUTE 或 VERIFYTIMING，默认保留布线行为。运行 `libero SCRIPT:<本技能>/scripts/run_placeroute.tcl` 后读回所选阶段的 tool state，并核对同次文件。验证缺省值时要区分“工程早已生成文件”和“本轮工具运行完成”。
