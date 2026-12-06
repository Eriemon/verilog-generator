# Lattice · 定位并复验缺源或错误绑定

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## Radiant：有源文件，但选错 implementation

从技能目录检查[双实现 RDF 片段](source_sets.rdf)。两个实现有同名顶层，但 Source 记录不同。

```shell
python scripts/check_radiant_source.py examples/source_sets.rdf --impl board_a --source registered_rom.v
python scripts/check_radiant_source.py examples/source_sets.rdf --impl board_b --source registered_rom.v
```

第一条在 board_a 中找到声明；第二条返回非零，即使 `file_exists` 仍为真。下一步是核对原生 `radiantc` 命令的 `-impl` 和该实现的源列表。只在全 XML 中搜索模块名会把另一实现的命中误当作本实现的证据。[RDF 核对脚本](../scripts/check_radiant_source.py)

Diamond 应从 LDF 的活动实现和对应综合日志核实，iCEcube2 从所选前端工程与 EDIF 交接核实。该解析器仅识别 Radiant XML。字段对照 Lattice 官方 CSI-to-PCIe 参考工程提交 `88c987c` 的 `fpga_lfcpnx/radiant/mipi_csi_to_pcie.rdf`。

## 构造并定位一个缺源错误

从本技能 `examples` 目录运行。第一条故意只提供[测试台](tb_registered_rom.sv)，先保存 stderr 和退出码。第二条用 [Python 日志索引](../scripts/index_diagnostics.py)列出候选消息及原文行号。

```shell
iverilog -g2012 -s tb_registered_rom -o incomplete.vvp tb_registered_rom.sv 2> elaborate.log
python ../scripts/index_diagnostics.py elaborate.log
iverilog -g2012 -s tb_registered_rom -o complete.vvp registered_rom.v tb_registered_rom.sv
```

- 第一次应非零退出，并出现 `Unknown module type: registered_rom`。打开消息指向的 `dut` 例化处，对比编译清单与[模块定义](registered_rom.v)。第三条仅补回缺少的定义，应成功生成新的编译产物。
- 应用到工程日志时，保留第一条有独立原因的诊断、文件、行号和实际实例层次。若只看见“后端缺少网表”，向前追到生成该网表的阶段。修正后重跑相同顶层和器件。日志索引退出零只表示找到了候选消息。
