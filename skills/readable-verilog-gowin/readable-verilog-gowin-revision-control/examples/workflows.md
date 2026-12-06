# 高云 Gowin EDA · 独立重建及缺件、差异判定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：重建成功但得到的 FS 不是指定工程

先由 Tcl 的 top_module 和 output_base_name 建立“顶层 → 输出基名 → 实现目录”的对应。若工程目录里有多份 .fs，只接受本次 P&R 日志指向且新生成的那一份。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath build.tcl -Pattern 'set_device|top_module|output_base_name|use_sspi_as_gpio|use_done_as_gpio|^run '
```

- **判断与复验**　按 GPRJ 里的 type 与 enable 恢复输入。对比两次启用的 CST/SDC、包含目录和涉及复用管脚的选项；输出名相同但管脚选项不同，不能据此判断板级等价。
- **交付证据**　先判断两份构建是否都到达同一阶段，再比较构建输入、资源、时序与最后交付文件。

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

移交 `.gprj` 时，导出实际启用的文件及其类型，而非对 `src` 目录作通配。嵌套的 PLL 和 FIFO 目录可能同时有例化模板、生成源码和仿真模型；保留项目选择的那一组，并在新目录验证相对路径。 可在 `sipeed/Tang-Nano-examples`（`b4f628a`） 的 `nano/nano.gprj` 核对。

## 把决定输出名和器件功能的选项纳入移交

记录 `set_device` 的系列及具体料号、`-output_base_name`、头文件搜索路径、CST/SDC 和启用的复用脚选项。执行 `run all` 后从当前工程的 `impl/pnr` 取与输出基名相符的 `.fs`。仿真、生成码流、写入器件分属不同结果，分别登记。

## 按目标阶段复现

在干净工程副本中设置环境变量 GOWIN_PROJECT。现有脚本默认运行综合；指定 GOWIN_REBUILD_STAGE 为 syn、pnr 或 all 可选择当前交付终点。提供其他值时在打开工程之前报错。运行 `gw_sh <本技能>/scripts/synthesize_project.tcl` 后核对相应阶段的本轮报告与文件。
