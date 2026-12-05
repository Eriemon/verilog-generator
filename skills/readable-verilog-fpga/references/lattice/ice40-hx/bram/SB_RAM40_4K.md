# SB_RAM40_4K 与 SB_SPRAM256KA：按位屏蔽和按半字节写使能

**适用目标**　lattice / iCE40 HX / bram。`SB_RAM40_4K` 有独立读写端口；负沿变体、READ_MODE/WRITE_MODE 与 MASK 参照技术库。

iCE40 EBR 用 READ_MODE=WRITE_MODE=0 配成 256×16，具有独立读写端口。UltraPlus 的 SPRAM 是另一类 16K×16 单端口存储，地址、掩码极性和电源控制均不同。

## 用途

用 iCE40 的 4 Kbit 嵌入式 RAM 存放小型双端口缓冲区。读端和写端可以使用各自的地址与时钟，写掩码决定哪些位保留旧值。

## 端口与参数

| 功能 | SB_RAM40_4K | SB_SPRAM256KA（仅相应 UltraPlus） |
|---|---|---|
| 地址 | RADDR/WADDR 各 11 位，模式 0 用低 8 位 | ADDRESS[13:0]，读写共用 |
| 使能 | RCLKE 和 RE 同时有效才读，WCLKE 和 WE 同时有效才写 | CHIPSELECT 有效时按 WREN 选择读写 |
| 数据 | RDATA/WDATA 各 16 位 | DATAOUT/DATAIN 各 16 位 |
| 局部写 | MASK[15:0] 中 1 表示保护原位 | MASKWREN[3:0] 中 1 表示允许写相应 nibble |
| 电源与初始化 | 可按 EBR 模板提供 INIT_x | 正常工作 STANDBY=0、SLEEP=0、POWEROFF=1；不要假定上电全零 |

## 接线与时序

下例两端同钟且读写分拍，也可分别接读写时钟；异步同址访问需上层避让。SPRAM 节省大容量单口空间，但不能给两个独立时钟的 FIFO 各分配一个端口。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`q` 对应 `o_read_data`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: SB_RAM40_4K
// Module Name: sb_ram40_4k_example
// Description: Uses SB_RAM40_4K for block RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: SB_RAM40_4K.md
// Dependencies: SB_RAM40_4K
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: SB_RAM40_4K
// 模块名称: sb_ram40_4k_example
// 模块说明: 用 iCE40 的 4 Kbit 嵌入式 RAM 存放小型双端口缓冲区。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: SB_RAM40_4K.md
// 依赖文件: SB_RAM40_4K
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module sb_ram40_4k_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // RCLK：读端上升沿时钟

	//------------------读端口------------------//
	input wire i_rd_en,                         // RE：高时发起一次读
	input wire [7:0] i_raddr,                   // 读端口字地址

	//------------------写端口------------------//
	input wire i_wr_en,                         // WE：高时在有效沿执行写入
	input wire [7:0] i_waddr,                   // 写端口字地址
	input wire [15:0] i_wdata,                  // WDATA：16 位待写字

	//----------------存储器访问----------------//
	input wire [15:0] i_mask,                   // MASK：16 位逐位掩码；1 保留旧位，0 允许更新
	output wire [15:0] o_read_data              // RDATA：16 位同步读数据
);

	//--------------模块实例化区域--------------//
	// 8 位字地址，高位清零；写屏蔽按位高有效。
	SB_RAM40_4K #(
		.READ_MODE(0),                          // 参数，0 选择 256×16 的读组织。
		.WRITE_MODE(0)                          // 参数，0 选择相同的 256×16 写组织。
	)u_words(
		.RCLK(i_clk),                           // 1 位，读端上升沿时钟。
		.RCLKE(1'b1),                           // 1 位，读端时钟使能恒高。
		.RE(i_rd_en),                           // 1 位，高时发起一次读。
		.RADDR({3'b000, i_raddr}),              // 11 位，模式 0 仅用低 8 位字地址，高 3 位补零。
		.RDATA(o_read_data),                    // 16 位，16 位同步读数据。
		.WCLK(i_clk),                           // 1 位，写端与读端共用本例时钟。
		.WCLKE(1'b1),                           // 1 位，写端时钟使能恒高。
		.WE(i_wr_en),                           // 1 位，高时在有效沿执行写入。
		.WADDR({3'b000, i_waddr}),              // 11 位，8 位写字地址零扩展为 11 位物理口。
		.WDATA(i_wdata),                        // 16 位，16 位待写字。
		.MASK(i_mask)                           // 16 位，16 位逐位掩码；1 保留旧位，0 允许更新。
	);
endmodule
```

## 输入与预期

![本例时序](sb_ram40_4k-timing.svg)

[WaveDrom 源文件](sb_ram40_4k-timing.json)

共钟读写，先写地址 0、1，再在不写同址时读回。读结果在有效读沿后观察。

全写地址 5=0xAA55；再以 MASK=0xFF00 同址写 0x1234，读沿后应得到 0xAA34。换 UltraPlus SPRAM 时等价低字节写使能为 MASKWREN=0011。将掩码接反会产生 0x1255。

[Lattice iCE40 Technology Library](https://www.latticesemi.com/-/media/LatticeSemi/Documents/TechnicalBriefs/FPGA-TN-02026-3-2-iCE40-Technology-Library.ashx?document_id=52206) · [GitHub · iCE40 模型](https://github.com/YosysHQ/yosys/blob/main/techlibs/ice40/cells_sim.v)

### 本系列依据

- [iCE40 技术库](https://www.latticesemi.com/-/media/LatticeSemi/Documents/TechnicalBriefs/FPGA-TN-02026-3-2-iCE40-Technology-Library.ashx?document_id=52206)
- [GitHub · Yosys iCE40 原语声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/ice40/cells_sim.v)
