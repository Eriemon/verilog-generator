# MMCME2_BASE：50 MHz 输入产生 100 MHz

**适用目标**　xilinx / Zynq-7000 / clock。`BUFG`、`MMCME2_BASE`、`PLLE2_BASE`；按输入范围与反馈配置锁定后释放逻辑。

7 Series 的定频 MMCM。本例 CLKIN1=50 MHz，DIVCLK_DIVIDE=1，CLKFBOUT_MULT_F=16，CLKOUT0_DIVIDE_F=8，目标 VCO=800 MHz。是否满足 PFD/VCO 上下限须按具体器件速度级核对。

## 用途

从稳定参考时钟产生与其同源、频率不同的工作时钟。适合板上参考频率与模块所需频率不同的设计，应按反馈路径、分频比及 VCO 范围选择配置。

## 端口与参数

| formal/参数 | 宽度或值 | 连接与时序 |
|---|---|---|
| CLKIN1、CLKIN1_PERIOD | 输入 1、20.0 ns | 与输入约束周期一致 |
| CLKFBOUT、CLKFBIN | 出/入，各 1 | 本例经 BUFG 闭合内部反馈 |
| CLKOUT0 | 输出 1 | 经 BUFG 驱动 fabric；目标周期 10 ns |
| PWRDWN、RST | 入，各 1 | 常规工作 PWRDWN=0，按数据手册满足高有效复位脉宽 |
| LOCKED | 出 1 | 已锁定指示，作为复位控制输入使用 |

## 接线与时序

只把输出钟接入专用时钟网络，后级复位在新域同步解除。相移、外反馈、占空比和动态重配置属于不同配置，本例不启用。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: MMCME2_BASE
// Module Name: mmcme2_base_example
// Description: Uses MMCME2_BASE, BUFG for clock management.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: MMCME2_BASE.md
// Dependencies: MMCME2_BASE, BUFG
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: MMCME2_BASE
// 模块名称: mmcme2_base_example
// 模块说明: 从稳定参考时钟产生与其同源、频率不同的工作时钟。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: MMCME2_BASE.md
// 依赖文件: MMCME2_BASE、BUFG
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module mmcme2_base_example
(
	//----------------时钟与复位----------------//
	input wire i_clk50,                         // CLKIN1：50 MHz 参考输入
	input wire i_reset,                         // RST：高有效复位，按器件最小脉宽驱动

	//-----------------时钟管理-----------------//
	output wire o_locked,                       // LOCKED：锁定指示，供后级复位控制

	//----------------时钟与复位----------------//
	output wire o_clk100                        // O：供业务逻辑使用的 100 MHz 全局时钟
);

	//-----------------其他信号-----------------//
	// 反馈与输出各使用自己的全局缓冲。
	wire clk_raw;                               // 进入输出缓冲器之前的时钟
	wire fb_raw;                                // 进入反馈缓冲器之前的时钟
	wire fb_global;                             // 已经过全局缓冲的反馈时钟

	//--------------模块实例化区域--------------//
	// MMCME2_BASE：从稳定参考时钟产生与其同源、频率不同的工作时钟。
	MMCME2_BASE #(
		.CLKIN1_PERIOD(20.0),                   // 参数，输入周期 20 ns，对应 50 MHz。
		.DIVCLK_DIVIDE(1),                      // 参数，参考输入除 1 后进入鉴相环。
		.CLKFBOUT_MULT_F(16.0),                 // 参数，反馈倍频 16，本例 VCO 为 800 MHz。
		.CLKOUT0_DIVIDE_F(8.0)                  // 参数，VCO 除 8，目标输出为 100 MHz。
	)u_mmcm(
		.CLKIN1(i_clk50),                       // 1 位，50 MHz 参考输入。
		.CLKFBIN(fb_global),                    // 1 位，反馈输入，接全局缓冲后的反馈钟。
		.CLKFBOUT(fb_raw),                      // 1 位，原始反馈输出，送入反馈 BUFG。
		.CLKOUT0(clk_raw),                      // 1 位，未缓冲的倍分频输出，送到输出 BUFG。
		.LOCKED(o_locked),                      // 1 位，锁定指示，供后级复位控制。
		.PWRDWN(1'b0),                          // 1 位，固定低电平，保持 MMCM 上电。
		.RST(i_reset)                           // 1 位，高有效复位，按器件最小脉宽驱动。
	);
	// 将反馈时钟接入全局时钟网络。
	BUFG u_fb(
		.I(fb_raw),                             // 1 位，反馈 BUFG 输入，来自 CLKFBOUT。
		.O(fb_global)                           // 1 位，反馈全局网络，返回 CLKFBIN。
	);
	// 缓冲输出时钟，驱动本地时钟域。
	BUFG u_out(
		.I(clk_raw),                            // 1 位，输出 BUFG 输入，来自 CLKOUT0。
		.O(o_clk100)                            // 1 位，供业务逻辑使用的 100 MHz 全局时钟。
	);
endmodule
```

## 输入与预期

![本例时序](mmcme2_base-timing.svg)

[WaveDrom 源文件](mmcme2_base-timing.json)

已锁定、忽略传播延迟。50 MHz 输入与 100 MHz 输出的半周期分别为 10 ns 和 5 ns。

复位释放后等待实际 LOCKED，再取多个完整输出周期验证 10 ns。让复位重来，检查用户状态直到重新锁定并在 clk100 域放行后才活动。仿真锁定耗时不能直接作为板上固定等待常数。

[AMD UG953 MMCME2_BASE](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/MMCME2_BASE)

### 本系列依据

- [UG953 器件库](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries)
- [MIG 用户接口](https://docs.amd.com/r/en-US/mig/User-Interface)
