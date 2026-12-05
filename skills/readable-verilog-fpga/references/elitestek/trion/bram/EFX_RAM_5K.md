# EFX_RAM_5K 与 EFX_RAM10：同一数据宽度在两代器件怎样接

**适用目标**　elitestek / Trion / bram。`EFX_RAM_5K` 为 Quantum Trion 存储原语；按读写时钟和写模式设置参数。

Trion 的 5 Kbit 原语本例配置 256×16，Titanium 的 10 Kbit 原语相同宽度可配 512×16。下列完整例化是 Trion 版；右侧列给出迁移到 Titanium 时必须处理的差异。

## 用途

将用户字存入 Efinix 嵌入式 RAM，供写入逻辑与读取逻辑分别寻址。适合需要同步读出、并且必须明确读延迟和同址读写行为的表或缓存。

## 端口与参数

| 连接项 | Trion EFX_RAM_5K | Titanium EFX_RAM10 |
|---|---|---|
| READ_WIDTH、WRITE_WIDTH | 均设 16，用户字地址 8 位 | 均设 16，用户字地址 9 位 |
| WCLK、WCLKE | 写时钟与时钟使能 | 同名；另有 WADDREN 控制地址捕获 |
| WE | 单位写使能 | WE[1:0]，整字写开启所需的两个 lane |
| RCLK、RE、RDATA | 读时钟、读使能、返回数据 | 另有 RADDREN、RST，复位行为取决于 RESET_RAM/RESET_OUTREG |
| OUTPUT_REG | 0 为无额外输出寄存 | 1 增加读输出级，须延迟用户 valid |
| WRITE_MODE | 同钟可选 READ_FIRST 等 | 同址行为随模式；异步使用时避免读写物理地址冲突 |

## 接线与时序

当 write、read 均有效且访问不同地址，可每拍读一个字并写一个字。本例单钟、读写分拍；不同钟按 Trion 指南选择 READ_UNKNOWN，并由上层避免碰撞。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`q` 对应 `o_read_data`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: EFX_RAM_5K
// Module Name: efx_ram_5k_example
// Description: Uses EFX_RAM_5K for block RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: EFX_RAM_5K.md
// Dependencies: EFX_RAM_5K
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: EFX_RAM_5K
// 模块名称: efx_ram_5k_example
// 模块说明: 将用户字存入 Efinix 嵌入式 RAM，供写入逻辑与读取逻辑分别寻址。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: EFX_RAM_5K.md
// 依赖文件: EFX_RAM_5K
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module efx_ram_5k_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // WCLK：写入时钟，本例与读时钟相同

	//------------------写端口------------------//
	input wire i_wr_en,                         // WE：高时接受一个整字写入
	input wire [7:0] i_waddr,                   // WADDR：8 位用户字地址，范围 0 至 255
	input wire [15:0] i_wdata,                  // WDATA：16 位写数据

	//------------------读端口------------------//
	input wire i_rd_en,                         // RE：高时接收读地址
	input wire [7:0] i_raddr,                   // RADDR：8 位用户读地址

	//----------------存储器访问----------------//
	output wire [15:0] o_read_data              // RDATA：16 位读数据，在有效读沿后采样
);

	//--------------模块实例化区域--------------//
	// Trion：字地址而非字节地址；信号宽度 8/16 位。
	EFX_RAM_5K #(
		.READ_WIDTH(16),                        // 参数，每次读取 16 位，对应 256 个字。
		.WRITE_WIDTH(16),                       // 参数，每次写入 16 位，与读口同宽。
		.OUTPUT_REG(1'b0),                      // 参数，关闭额外输出寄存级。
		.WRITE_MODE("READ_FIRST")               // 参数，同钟同址时配置为读旧值。
	)u_ram(
		.WCLK(i_clk),                           // 1 位，写入时钟，本例与读时钟相同。
		.WCLKE(1'b1),                           // 1 位，写端时钟使能恒高。
		.WE(i_wr_en),                           // 1 位，高时接受一个整字写入。
		.WADDR(i_waddr),                        // 8 位，8 位用户字地址，范围 0 至 255。
		.WDATA(i_wdata),                        // 16 位，16 位写数据。
		.RCLK(i_clk),                           // 1 位，读时钟，使用同一上升沿。
		.RE(i_rd_en),                           // 1 位，高时接收读地址。
		.RADDR(i_raddr),                        // 8 位，8 位用户读地址。
		.RDATA(o_read_data)                     // 16 位，16 位读数据，在有效读沿后采样。
	);
endmodule
```

## 输入与预期

![本例时序](efx_ram_5k-timing.svg)

[WaveDrom 源文件](efx_ram_5k-timing.json)

共钟读写，先写地址 0、1，再在不写同址时读回。读结果在有效读沿后观察。

先写地址 0x03=0x0123，下一有效读沿读地址 3，应见 0123。再写地址 0x83=0xABCD，检查两字独立。迁移为 512×16 后，再测地址 0x103，能揭示遗漏第九个地址位。若需依赖同址读旧值，在同步 READ_FIRST 配置下先写已知旧值再制造同址冲突。

[Trion 5K 原语](https://www.efinixinc.com/docs/efinity-quantum-primitives-ug-v4.4.pdf#page=12) · [Titanium 10K 原语](https://www.efinixinc.com/docs/efinity-quantum-ti-primitives-ug-v2.0.pdf#page=25) · [GitHub · Trion 映射](https://github.com/YosysHQ/yosys/blob/main/techlibs/efinix/brams_map.v)

### 本系列依据

- [易灵思系列及 Efinity 工具入口](https://www.elitestek.com/index.html)
- [Trion I/O 与 DDIO](https://www.efinixinc.com/docs/trion-interfaces-ug-v8.5.pdf)
- [Trion 原语表](https://www.efinixinc.com/docs/efinity-quantum-primitives-ug-v4.4.pdf)
- [Efinity FIFO IP 与版本说明](https://www.efinixinc.com/support/ip/fifo.php)
