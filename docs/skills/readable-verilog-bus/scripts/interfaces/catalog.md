# 接口参考目录

`profiles` 在目录名称的连接符处允许空格、连字符、下划线或省略分隔。记录每个命中的起止位置，按起点升序、终点降序选择不重叠的名称。这样 AXI4-Stream 内嵌的 AXI4 被排除，桥接描述中另外出现的 AXI4 仍会保留。显式协议参数继续优先。

`profiles(requested, context=...)` 优先按显式参数查表。没有显式参数时，可在需求文本中匹配目录标题及别名，使用 ASCII 字母数字的词界区分协议与长标识符，支持中文紧邻 UART。CAN 使用原拼写以避开英文助动词。文本匹配结果由调度器标记为待核实的协议线索。

storage 与 fabric-debug 分开记录存储层次、片上互连和调试接口；原族增补高速链路、摄像头/显示、串行和现场接口。TL-UL/UH/C 共用 tilelink 工程前缀，Aurora 和 SFP 的变体保留自身条目；PS/2、J-Link、1-Wire、D-PHY 和 CSI-2 采用可直接用作 Verilog 标识符的协议标记。

industrial 族按网络传输、寄存器协议、现场控制器和编码器边界查询；sampling 族把转换方向、物理采样接口、JESD 版本及 DSP 样本接口分别列出。CANopen 的应用端口使用 canopen；SPI/LVDS/并行转换器以 adc 或 dac 标识所属采样端；I/Q 样本用 iq。跨层任务可同时选择多个端点。

video 族覆盖项目九端口像素流和外部显示链路，host-link 族区分主机协议、桥接芯片料号与模块形态。DisplayPort、V-by-One HS、QSFP 变体和 SDI 速率变体分别复用 dp、vbyone、qsfp 和 sdi 工程标记。查询保留具体端点身份，例如 eDP、FT2232H、QSFP28 或 12G-SDI。

`port_prefix` 给出工程端口的协议标记，版本共用信号体系时复用标记，AXI 存储器映射、Lite 和 Stream 分别取 axi、axi_lite、axis。桥接接线另按具体端口归属选取，例如 SGMII PCS 的 GMII 客户侧使用 gmii。

族页给每个正式协议名提供可点击的第三级页面。目录索引只读族页，命中后再读该协议的独立文件。输出的 guidance 保留族摘要，reference 与 detail 是协议页路径及正文，family_reference 返回上级。别名与不同大小写共用同一文件；桥接查询可得到两端独立的设计说明。

profiles 从总线技能的 references/profiles/*.md 读取族索引；源码与安装副本按技能根定位。构建 Python wheel 时，setuptools 将同一 references 目录映射为 verilog_generator.interfaces.references，查询返回当前安装位置可打开的文件路径。缺少资料目录时报告实际路径；二级标题描述具体变体，以分号区分共享段落的不同规范，以竖线分隔同一名称的别名。key 统一大小写、常用连接符及 I²C 的拼法。一次查询可返回多个端点的指导，重复别名只出现一次。未收录名称原样返回 needs_specification，以便补充器件或工程规范。纯标准库实现，无网络请求，也不产生 RTL 或协议符合性证明。

USB3.0 的工程前缀为 usb3。CAUI-4 和 CAUI-10 共用 caui 前缀，保留独立页面、lane 数及线速。NoC、OCP 和 OPB 从片上互连索引查询。
