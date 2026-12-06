# 安路 TD · 独立重建及缺件、差异判定

## 先核对可移交的原生清单

在技能根运行 `python scripts/check_replay_inputs.py examples/replay_inputs.al --root examples --stage syn`。此[教学工程片段](replay_inputs.al)应能找到 HDL 和 SDC；在工作副本把其中一个文件名改成不存在的路径，再运行应非零退出并显示缺件。只有两次构建均来自完整的受控输入时，后面的产物对比才有意义。

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：导出 Tcl 能运行，移交目录仍不完整

为原工程各做一次根目录和 IP 子目录的路径解析。PicoRV32 工程同时有来自上级目录的设计源和 al_ip 下的包装；只复制 .al 所在的一层会漏前者。再由 IPC 的初始化字段追到实际图像。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath build.tcl -Pattern '^\s*(cd|source|file copy)\s'
```

- **判断与复验**　复验顺序为文件可读、顶层可展开、综合完成、实现完成、位流复制成功。比如实现产生 .bit 而分发目录没有新文件，应只重查复制目标和日志，不把它归为综合失败。
- **交付证据**　交付清单应能指出每个外部引用的来源、重建工作目录和最后一个有本轮产物的阶段。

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

## 拆开综合、实现和复制三个失败点

有些 TD 重放入口先进入 `*_Runs/syn_1` 执行 `syn_1.tcl`，再进入相邻 `phy_1` 执行 `phy_1.tcl`，最后把生成的 `.bit` 复制到结果目录。移交时记录两个脚本各自的工作目录；按先后检查阶段日志、原始位流和最终副本。若失败只发生在最后复制，报告构建已达到的阶段。
