# 双口 RAM 包装：地址单位、局部写入和碰撞合同

**适用目标**　altera / Agilex 7 / bram。M20K、MLAB；eSRAM 需按具体器件确认。按双端口模式选择受支持的内存 IP。 下例为接口设计或推断接法，是否能映射取决于该料号和配置。

适用于通过 IP 或推断使用存储的系列。例取 1024×32、4 个字节写使能、同步读、一拍返回。将逻辑上的字地址、字节使能及延迟与 IP 的生成声明逐项对齐。

## 用途

用可综合 RTL 描述按字节写入、按地址同步读出的缓存。适合先固定接口和读写同址时的可见值，再用目标器件的综合报告核对块 RAM 映射。

## 端口与参数

| 信号 | 类型 | 连接 |
|---|---|---|
| i_addr | 入 10 位 | 外部字节偏移 addr[11:2]，低两位按总线对齐规则处理 |
| din、q | 入/出，各 32 位 | 采用小端字节 lane0=bits[7:0] |
| we | 入 4 位 | 本例每位 1 允许写一个 byte；物理 RAM 的 mask 极性可能相反 |
| en、clk | 入，各 1 位 | 有效上升沿访问。读数据返回时另配 valid |
| 读写同址 | 工程模式 | 指定旧数据、新数据或不关心；异步双口另定义所有权 |

## 接线与时序

举例：当前字 0x11223344，用 we=0101 写 0xAABBCCDD，应保留 lane3 与 lane1，新字为 0x11BB33DD。以下是单字的参考计算，可用作验证模型，不约束厂商如何实现存储。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`en` 对应 `i_enable`、`we` 对应 `i_write_enable`、`din` 对应 `i_write_data`、`q` 对应 `o_read_data`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: ram-wrapper
// Module Name: ram_wrapper_example
// Description: Demonstrates block RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: ram-wrapper.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: ram-wrapper
// 模块名称: ram_wrapper_example
// 模块说明: 用可综合 RTL 描述按字节写入、按地址同步读出的缓存。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: ram-wrapper.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module ram_wrapper_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // 逻辑工作时钟

	//----------------存储器访问----------------//
	input wire i_enable,                        // 允许本次存储访问
	input wire [9:0] i_addr,                    // 本次事务的访问地址
	input wire [3:0] i_write_enable,            // 更新所选地址的写选通
	input wire [31:0] i_write_data,             // 存储器写入数据
	output reg [31:0] o_read_data               // 存储器读出数据
);

	//----------------寄存器信号----------------//
	// 1024 × 32 同步读 RAM，每个写选通更新一个字节。
	reg [31:0] mem_words [0:1023];              // 按字地址索引的数据阵列

	//-----------------整数变量-----------------//
	// 遍历写掩码各位及相应的字节通道。
	integer lane;                               // 写选通的字节索引

	//-------------主要任务处理区域-------------//
	// 使能沿按写选通逐字节更新所选地址。
	always@(posedge i_clk)begin
		if(i_enable)begin
			for(lane = 0; lane < 4; lane = lane + 1)begin
				if(i_write_enable[lane])mem_words[i_addr][8*lane +: 8] <= i_write_data[8*lane +: 8];
			end
		end
	end

	// 读写同址时，非阻塞赋值令 o_read_data 在写入沿取得旧字。
	always@(posedge i_clk)begin
		if(i_enable)o_read_data <= mem_words[i_addr];
	end
endmodule
```

## 输入与预期

![本例时序](ram-wrapper-timing.svg)

[WaveDrom 源文件](ram-wrapper-timing.json)

两次写入不同字，再在有效读沿后取样；写期间的输出省略。

检查字 0、1、1023 的独立性；关闭 en 时改变输入，q/valid 应符合指定保持约定。同址旧数据模式下先写已知内容再写新值，当沿观察旧值、随后读新值。异步双口若未规定近边沿冲突，scoreboard 将冲突列为非法激励，另验证仲裁能避免它。

[Lattice EBR 模式](https://media.latticesemi.com/-/media/LatticeSemi/Documents/ApplicationNotes/EH/FPGA-TN-02204-1-6-ECP5-and-ECP5-5G-Memory-Usage-Guide.ashx?document_id=50466) · [EQ6HL45 存储模式](https://www.ehiway.cn/uploads_file/20241220/20241220184822_488.pdf#page=24)

### 本系列依据

- [Agilex 7 存储模式/IP 表](https://docs.altera.com/r/docs/683241/25.1/agilextm-7-embedded-memory-user-guide/agilextm-7-supported-embedded-memory-ips)
- [F-Tile Direct PHY](https://docs.altera.com/r/docs/683872/26.1.1/f-tile-architecture-and-pma-and-fec-direct-phy-ip-user-guide/designing-with-f-tile-pma/fec-direct-phy-ip)
