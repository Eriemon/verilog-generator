# Efinix Efinity · 独立重建及缺件、差异判定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 调用与输入清单

- 调用示例：`$readable-verilog-efinity-revision-control 从空目录重建工程到 bitstream，核对器件、接口配置及最终报告。`
- 取工程 XML 中的器件、顶层、工作流、源文件顺序、包含路径、参数及约束。分离设计源、testbench 与生成输出。若工程采用 Interface Designer，保留对应的接口设计输入（例如工程引用的 `.peri.xml`）；统一流程则按项目实际引用收集约束。
- 保存 IP 实例的配置、初始化文件、可重放的生成脚本和无法再生成的交付网表。清单中的相对路径应在新副本内解析。原工程与重建目录分别从其输入开始，禁止把上一次的 outflow 当作重建输入。

## Efinity 原生重建

1. 在新的工作目录用已初始化的 Efinity 命令环境打开工程。仅要求综合时运行 `efx_run.py rom.xml --flow map`；目标为位流时运行下列命令。Windows 使用 `efx_run.bat`。

```shell
efx_run.py rom.xml --flow compile
```

2. 保存退出码、各阶段日志和本轮生成的结果。核对逻辑顶层、器件与封装、接口约束读取、映射资源、setup/hold 及 bitstream。编译到位流即达到该构建终点，下载器不参与重建。
3. 清单仅对确定性文件比较字节。若原生报告带时间戳或种子不同，保留差异并逐项比较实际工程指标。

CLI 用户指南区分 `map`、`pnr`、`compile` 和 `program`。以请求的最后阶段决定重建清单和验收产物。[Efinity Command-Line Interface User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-CLI)

## 在干净目录重放 IP、接口和位流三个环节

对使用生成脚本的工程，依次保留 IP 配置脚本、接口生成脚本及它们读入的原始描述，再检查生成的 `.peri.xml`、接口 SDC 和工程 XML 的引用关系。只复制下游 XML 容易漏掉生成依赖。原工程 XML 中缓存的上次通过标志只能作为历史记录；用本次构建日志和 outflow 中新生成的位流验收。

EVSoC 的不同器件目录可使用同名工程 XML 和同名顶层。验收重建前，先对照 `device_info` 下的 `family`、`device`，再核对 `sdc_file` 及每个 IP 的实例配置路径。顶层同名不足以认定两次构建指向同一板卡。 可在 `Efinix-Inc/evsoc`（`227d817`） 的 `cam_single/Ti60F225_dsi/edge_vision_soc.xml` 核对。

## 案例：只复制了 project.xml 和 ip/，干净构建找不到公共模块

从工程 XML 列出直接 HDL、.f、peri_file 和 sdc_file，把每个 .f 的间接输入一并纳入移交。EVSoC 的 source.f 中包括共享双口 RAM、图像处理和互连源码；干净目录缺其中一项就可能在 map 阶段停止。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath edge_vision_soc.xml -Pattern 'design_file|peri_file|sdc_file|ip_src_file'
```

- **判断与复验**　在源目录与干净目录各追踪一个同名叶模块的实际文件，验证相对路径基准相同。对比构建结果前，先检查两边的目标器件与时序模型。
- **交付证据**　对于无法重生成的输入，标明由谁提供以及在哪个阶段需要；不能用旧 outflow 填补缺件。

## 可独立运行的重建示例

在本技能的 `examples` 下建立 `baseline` 和 `rebuilt` 两个空目录，分别复制 `registered_rom.v`、`tb_registered_rom.sv` 和 `clock.sdc`。从两个目录各执行一次：

```shell
iverilog -g2012 -s tb_registered_rom -o rom.vvp registered_rom.v tb_registered_rom.sv
vvp rom.vvp > simulation.txt
```

两次本轮输出均应包含 `ROM_PASS words=4 holds=3`。返回 `examples`，按[文件清单](rebuild-files.json)比较输入和结果：

```shell
python ../scripts/compare_rebuild.py rebuild-files.json baseline rebuilt
```

- [比较脚本](../scripts/compare_rebuild.py)应返回 `files_match: true` 和每项的两个 SHA-256。删除重建副本中的 `simulation.txt` 再运行，应非零退出。
- 这个例子验证两次独立 RTL 仿真的可重复性。对真实 Efinity 工程另附上述工具链阶段证据。
