# 设计与使用手册示例

| 工程 | 设计规格 | 设计与使用手册 | 自检记录 |
|---|---|---|---|
| [I²S 双声道发送器](i2s-tx/) | [规格书](../../readable-verilog-spec/examples/i2s-tx/spec.md) | [PDF](i2s-tx/manual.pdf) · [Word](i2s-tx/manual.doc) · [Markdown](i2s-tx/manual.md) | [498 拍](i2s-tx/reports/simulation.txt) |
| [四路 SAD 三级流水线](sad4-pipeline/) | [规格书](../../readable-verilog-spec/examples/sad4-pipeline/spec.md) | [PDF](sad4-pipeline/manual.pdf) · [Word](sad4-pipeline/manual.doc) · [Markdown](sad4-pipeline/manual.md) | [23 拍](sad4-pipeline/reports/simulation.txt) |

## 逐文件说明

| 工程 | RTL | 测试台 | 参考模型 |
|---|---|---|---|
| I²S | [发送器](i2s-tx/docs/rtl/i2s_tx.v.md) | [分频与帧边界](i2s-tx/docs/tb/tb_i2s_tx.v.md) | 测试台按拍号推算输出 |
| SAD | [顶层](sad4-pipeline/docs/rtl/sad4_pipeline.v.md) · [单路绝对差](sad4-pipeline/docs/rtl/sad_abs_diff.v.md) | [流水线自检](sad4-pipeline/docs/tb/tb_sad4_pipeline.v.md) | [Python 模型](sad4-pipeline/docs/model/model.py.md) |

I²S 的 RTL 和测试台按原演示规格重新编写。这里的 498 拍来自本目录参考实现的复测。SAD 使用原工程的 RTL、测试台与 Python 模型。两组记录均保留本次运行的逐拍输出，未测量器件资源、时序或覆盖率。

## 复现

将选定的工程目录复制到可写目录。在副本根目录执行总手册附录中的 Icarus Verilog 命令。比较输出时，I²S 按场景编号和拍号查找 SAMPLE 行，SAD 按场景名和拍号查找 RVG_TRACE 行。

每个工程的 docs/spec/spec.json 是规格输入，docs/manual.md 是出版前的总册正文。逐文件说明与同名 PDF、DOC 存放在 docs 下对应的源码子目录中。工程根目录的 manual.md 由出版流程编入图表索引。

若要在已安装套件的 Python 环境中复核手册，请在工程副本根目录先运行 `python -m verilog_generator workspace --work-dir . --init` 补齐空目录，再运行 `python -m verilog_generator manual --work-dir .` 核对源码与文档。
