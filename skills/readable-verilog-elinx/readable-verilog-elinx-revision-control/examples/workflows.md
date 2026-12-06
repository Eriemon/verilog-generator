# 中科亿海微 eLinx · 独立重建及缺件、差异判定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：旁路变体与完整设计的文件名可能相同

搬迁前把实际综合 Tcl、设计根、VQM 与测试顶层成组登记。为正常和旁路设计分别建立运行目录，把对应的 MIF 放到该次模拟器工作目录；先比较两边生成网表所用的输入清单。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath design.vqm,ram_init.mif
```

- **判断与复验**　若短用例通过而长用例不通过，分别检查标签、测试顶层和所用网表，而不是复用较早的 PASS 行。分阶段保留库编译、网表编译和模拟器返回码。
- **交付证据**　移交只要求综合时交付新 VQM 和配置；要求复现门级验证时才将用例、库映射及运行日志列为输出。

## 可运行示例：从两次独立执行验证重建

1. 建立并列的空目录 `baseline`、`rebuilt`，分别从 `examples` 复制 `registered_rom.v`、`tb_registered_rom.sv`、`clock.sdc`。从各自的目录分别执行下列两行。例子使用 PATH 中的 Icarus 编译器及运行时。

```shell
iverilog -g2012 -s tb_registered_rom -o rom.vvp registered_rom.v tb_registered_rom.sv
vvp rom.vvp > simulation.txt
```

2. 两次均须从各自本轮日志看到 `ROM_PASS words=4 holds=3` 并核对退出码。以 `examples` 为两个工作目录的父目录，使用[比较脚本](../scripts/compare_rebuild.py)和[比较清单](rebuild-files.json)执行：

```shell
python ../scripts/compare_rebuild.py rebuild-files.json baseline rebuilt
```

3. 预期 `files_match: true`，每个列出的输入和输出有两份 SHA-256。删除工作副本的一份输出，检查应非零退出并报缺文件。两次运行的输入必须分别从受控文件恢复，输出必须独立生成。
4. 真实工程用受控源、约束、IP 配置及该阶段确定性产物替换清单。含时间戳或布局种子的产物先记录字节差异，再用同一器件、顶层、选项及基准核对资源、时序和实现阶段。报告应区分字节一致、已比对的工程指标和仍有差异的项目。

若门级仿真脚本在启动工作目录读取 MIF，重放时须把该次网表引用的文件放在对应位置。分别归档原语库清单、网表日志和最终运行 transcript；缺失初始化文件可能表现为读数错误，即使编译与绑定成功。 可在 `gcmsheng-hub/AFDX-End-System`（`3ebd2e4`） 的 `sim/psynth_bypass/run_psynth_variant.sh` 核对。

## 保留网表交接和后端工作目录

如果原工程以后端脚本读取 `.vqm` 和导出的 `.psf`，记录综合、布局脚本的启动目录和输入文件。分别保留该轮 `.place`、`.route`、`.fit.result` 和 `.psk` 中实际生成的产物。若只要求综合，以新网表和综合日志验收，旧位流不参与比较。
