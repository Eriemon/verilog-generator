# 从生成的 HDL 核对 IP 端口

`python -m verilog_generator bus-ports --top mig_ddr3 --veo mig_ddr3.veo mig_ddr3.v` 输出 JSON。使用实际工程的源文件和 include 路径。若父层覆写参数，指定父层为 top，另传 --instance top.u_mem，加入两层源码。省略 --veo 时只提取声明。

inspect_ports 调用 pyslang 展开所选实例，从 portList 逐个读取正式名称、方向、类型、展开位数、声明文件及行号。任何一个输入为 .sv 时按 SystemVerilog 解析。允许未提供内部黑盒的实现，结果限于所选层次的端口。未知顶层、非法源码或实例路径错误会返回诊断。

可选的 Vivado 实例模板须恰有一个匹配类型的实例，使用具名连接。分别报告模板缺项、额外项和显式留空；参数覆盖不参与端口计数。额外项使结果失败。缺项或留空仍须按方向和 IP 手册审查，尤其要落实输入的驱动。该命令不检查电气约束或板上运行。
