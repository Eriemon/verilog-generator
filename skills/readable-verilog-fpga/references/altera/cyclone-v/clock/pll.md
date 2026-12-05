# PLL/CCC 与复位：输出时钟何时可以放行

**适用目标**　altera / Cyclone V / clock。使用该系列 PLL IP 输出时钟与 SDC，核对 compensated clock 和复位。 下例为接口设计或推断接法，是否能映射取决于该料号和配置。

根据器件给定的输入分频、反馈倍频、输出分频范围，在 IP 配置器内选合法组合。示例仅用于核算：输入 50 MHz、输入除 1、反馈乘 16 得 800 MHz VCO，输出除 8 得 100 MHz；实际器件须另外满足 VCO、PFD 与输出范围。

## 用途

在 PLL 锁定后按输出时钟同步释放业务逻辑复位。适合系统上电或重新锁定后的启动控制；本页示例负责复位放行，时钟由工程中的 PLL 提供。

## 端口与参数

| 角色 | 域/方向 | 使用方法 |
|---|---|---|
| ref_clk | 专用输入 | 写入输入周期约束，按封装确认时钟能力 |
| clk_out | 专用输出 | 使用全局/区域网络，生成时钟约束与反馈方案匹配 |
| locked | 输出 1 位 | 表示配置规定的锁定条件，作为复位控制条件输入 |
| release_pipe | 目的域示例 2 位 | 失锁时断言复位，锁定后按目的时钟同步释放 |
| feedback | 模式相关 | 内部或外部补偿按模板闭环，错误反馈可能表面有钟而相位不对 |

## 接线与时序

不要用普通组合 AND 直接门控时钟。以下为允许异步断言的一个复位域示例；若下游核要求复位保持若干周期或等待额外 ready，应在此基础上计数。对 locked 毛刺有要求时先按厂商的失锁滤波约定处理。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: pll
// Module Name: pll_example
// Description: Demonstrates clock management.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: pll.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: pll
// 模块名称: pll_example
// 模块说明: 在 PLL 锁定后按输出时钟同步释放业务逻辑复位。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: pll.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module pll_example
(
	//----------------时钟与复位----------------//
	input wire i_board_reset_n,                 // 板级低有效复位

	//-----------------时钟管理-----------------//
	input wire i_pll_locked,                    // 锁相环锁定指示

	//----------------时钟与复位----------------//
	input wire i_clk_out,                       // 送往用户时钟域的输出时钟
	output wire o_domain_reset_n                // 同步释放后的本域低有效复位
);

	//-----------------其他信号-----------------//
	// 锁定以后，仅在新时钟的有效沿逐级释放本域复位。
	wire reset_async_n = i_board_reset_n && i_pll_locked; // 用于复位同步链的低有效复位条件

	//----------------寄存器信号----------------//
	// 复位解除后移入高电平，将释放沿同步到输出时钟域。
	reg [1:0] reg_release_pipe;                 // 末级置位时允许本时钟域退出复位

	//-------------主要任务处理区域-------------//
	// 复位断言时异步清零，解除后用两个输出时钟沿同步释放。
	always@(posedge i_clk_out or negedge reset_async_n)begin
		if(!reset_async_n)reg_release_pipe <= 2'b00;
		else reg_release_pipe <= {reg_release_pipe[0], 1'b1};
	end

	//---------------输出信号连线---------------//
	// 用同步链末级释放本域的低有效复位。
	assign o_domain_reset_n = reg_release_pipe[1];
endmodule
```

## 输入与预期

![本例时序](pll-timing.svg)

[WaveDrom 源文件](pll-timing.json)

锁定与板级复位均已满足后，两个输出域上升沿依次移入 1。

clk_out 停止时撤销 locked，应能立即进入复位。重新锁定并在第一个有效沿前满足恢复时间，前两拍 release_pipe 依次为 01、11。周期实测应为约 10 ns；时序报告要能从输入约束追到真实 generated clock。

[Spartan-6 Clocking Resources](https://docs.amd.com/api/khub/documents/uZmELOYPcEuAutWXD8u6FA/content) · [H7 时钟资源及 PLL 指南](https://www.hercules-micro.com/index/index/core?id=16)

### 本系列依据

- [Cyclone V 嵌入存储](https://docs.altera.com/r/docs/683375/current/cyclone-v-device-handbook-volume-1-device-interfaces-and-integration/embedded-memory-features)
- [Cyclone V 器件手册](https://community.altera.com/t5/s/jgyke29768/attachments/jgyke29768/fpga-device/81205/1/cyclone5_handbook.pdf)
- [Cyclone V GX/GT/SX/ST 收发器表](https://docs.altera.com/r/docs/683801/current/cyclone-v-device-datasheet/transceiver-specifications-for-cyclone-v-gx-gt-sx-and-st-devices)
