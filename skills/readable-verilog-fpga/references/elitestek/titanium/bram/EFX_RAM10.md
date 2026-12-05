# EFX_RAM10 的 512×16 读写与字节使能

**适用目标**　elitestek / Titanium / bram。`EFX_RAM10` 为可配置 10 Kbit 存储原语，读写端口的深宽可分别选择。

Trion 的 5 Kbit 原语本例配置 256×16，Titanium 的 10 Kbit 原语相同宽度可配 512×16。下列例化为 Titanium 版。两代原语端口对照如下。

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
// Design Name: EFX_RAM10
// Module Name: efx_ram10_example
// Description: Uses EFX_RAM10 for block RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: EFX_RAM10.md
// Dependencies: EFX_RAM10
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: EFX_RAM10
// 模块名称: efx_ram10_example
// 模块说明: 将用户字存入 Efinix 嵌入式 RAM，供写入逻辑与读取逻辑分别寻址。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: EFX_RAM10.md
// 依赖文件: EFX_RAM10
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module efx_ram10_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // WCLK：写时钟，与读口同源

	//------------------写端口------------------//
	input wire i_wr_en,                         // 写入许可
	input wire [8:0] i_waddr,                   // WADDR：9 位用户字地址，覆盖 512 项
	input wire [15:0] i_wdata,                  // WDATA：16 位待写字

	//------------------读端口------------------//
	input wire i_rd_en,                         // RE：本次读操作使能
	input wire [8:0] i_raddr,                   // RADDR：9 位读字地址

	//----------------存储器访问----------------//
	output wire [15:0] o_read_data              // RDATA：16 位读出字
);

	//--------------模块实例化区域--------------//
	// Titanium：512×16，两个写使能位共同控制整字写入。
	EFX_RAM10 #(
		.READ_WIDTH(16),                        // 参数，16 位读端口对应 512 个字。
		.WRITE_WIDTH(16),                       // 参数，16 位写端口与读端口同宽。
		.OUTPUT_REG(1'b0),                      // 参数，关闭额外读输出流水级。
		.WRITE_MODE("READ_FIRST")               // 参数，同钟读写冲突时选择读旧值。
	)u_ram(
		.WCLK(i_clk),                           // 1 位，写时钟，与读口同源。
		.WCLKE(1'b1),                           // 1 位，写端时钟使能固定有效。
		.WADDREN(1'b1),                         // 1 位，允许写地址寄存器采入新地址。
		.WE({2{i_wr_en}}),                      // 2 位，两条写使能均跟随整字请求，更新两个 lane。
		.WADDR(i_waddr),                        // 9 位，9 位用户字地址，覆盖 512 项。
		.WDATA(i_wdata),                        // 16 位，16 位待写字。
		.RCLK(i_clk),                           // 1 位，读请求采样时钟。
		.RE(i_rd_en),                           // 1 位，本次读操作使能。
		.RADDREN(1'b1),                         // 1 位，允许读端采样新地址。
		.RADDR(i_raddr),                        // 9 位，9 位读字地址。
		.RST(1'b0),                             // 1 位，本例不复位输出，固定低电平。
		.RDATA(o_read_data)                     // 16 位，16 位读出字。
	);
endmodule
```

## 输入与预期

![本例时序](efx_ram10-timing.svg)

[WaveDrom 源文件](efx_ram10-timing.json)

共钟读写，先写地址 0、1，再在不写同址时读回。读结果在有效读沿后观察。

先写地址 0x03=0x0123，下一有效读沿读地址 3，应见 0123。再写地址 0x83=0xABCD，检查两字独立。迁移为 512×16 后，再测地址 0x103，能揭示遗漏第九个地址位。若需依赖同址读旧值，在同步 READ_FIRST 配置下先写已知旧值再制造同址冲突。

[Trion 5K 原语](https://www.efinixinc.com/docs/efinity-quantum-primitives-ug-v4.4.pdf#page=12) · [Titanium 10K 原语](https://www.efinixinc.com/docs/efinity-quantum-ti-primitives-ug-v2.0.pdf#page=25) · [GitHub · Trion 映射](https://github.com/YosysHQ/yosys/blob/main/techlibs/efinix/brams_map.v)

### 本系列依据

- [易灵思系列及 Efinity 工具入口](https://www.elitestek.com/index.html)
- [Titanium 原语表 EFX_RAM10](https://www.efinixinc.com/docs/efinity-quantum-ti-primitives-ug-v2.0.pdf)
- [Efinity Interface Designer 支持矩阵](https://www.efinixinc.com/docs/efinity-python-api-v8.5.pdf)
- [Ti375 数据手册](https://www.efinixinc.com/docs/titanium375-ds-v1.7.pdf)
- [Efinity FIFO IP 与版本说明](https://www.efinixinc.com/support/ip/fifo.php)
