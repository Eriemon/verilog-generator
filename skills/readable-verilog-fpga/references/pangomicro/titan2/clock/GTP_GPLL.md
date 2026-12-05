# GTP_GPLL

**适用目标**　Pango Titan2 / clock。

50 MHz 输入经过内部 CLKOUTF 反馈生成 100 MHz。VCO 频率为 50 × 1 × 20 / 1 = 1000 MHz。其他输出悬空，静态配置一次；须按实际料号和速度等级核对输入频率、VCO 频率与布线限制。

## 用途

从稳定参考时钟产生与其同源、频率不同的工作时钟。适合板上参考频率与模块所需频率不同的设计，应按反馈路径、分频比及 VCO 范围选择配置。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_GPLL
// Module Name: gtp_gpll_example
// Description: Uses GTP_GPLL for clock management.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_GPLL.md
// Dependencies: GTP_GPLL
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_GPLL
// 模块名称: gtp_gpll_example
// 模块说明: 从稳定参考时钟产生与其同源、频率不同的工作时钟。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_GPLL.md
// 依赖文件: GTP_GPLL
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_gpll_example
(
	//----------------时钟与复位----------------//
	output wire o_clk,                          // CLKOUT0：主输出，目标 100 MHz

	//-----------------时钟管理-----------------//
	output wire o_locked,                       // LOCK：锁定状态，在业务域同步后使用

	//----------------时钟与复位----------------//
	input wire i_ref_clk,                       // CLKIN1：本例使用 50 MHz 参考钟
	input wire i_reset                          // RST：高有效复位
);

	//--------------模块实例化区域--------------//
	// GTP_GPLL：从稳定参考时钟产生与其同源、频率不同的工作时钟。
	GTP_GPLL #(
		.CLKIN_FREQ(50.0),                      // 参数，输入频率单位 MHz。
		.INTERNAL_FB("CLKOUTF"),                // 参数，通过 F 输出闭合内部反馈。
		.STATIC_RATIOI(1),                      // 参数，参考时钟不预分频。
		.STATIC_RATIOM(1),                      // 参数，反馈倍频系数为 1。
		.STATIC_RATIOF(20),                     // 参数，反馈分频为 20，与 M 共同确定 VCO。
		.STATIC_RATIO0(10),                     // 参数，输出 0 将 1 GHz VCO 除以 10。
		.STATIC_DUTY0(10)                       // 参数，输出 0 的高电平占半个周期。
	)u_core(
		.CLKOUT0(o_clk),                        // 1 位，主输出，目标 100 MHz。
		.CLKOUT0N(),                            // 1 位，附加时钟输出，本例无负载。
		.CLKOUT1(),                             // 1 位，附加时钟输出，本例无负载。
		.CLKOUT1N(),                            // 1 位，附加时钟输出，本例无负载。
		.CLKOUT2(),                             // 1 位，附加时钟输出，本例无负载。
		.CLKOUT2N(),                            // 1 位，附加时钟输出，本例无负载。
		.CLKOUT3(),                             // 1 位，附加时钟输出，本例无负载。
		.CLKOUT3N(),                            // 1 位，附加时钟输出，本例无负载。
		.CLKOUT4(),                             // 1 位，附加时钟输出，本例无负载。
		.CLKOUT5(),                             // 1 位，附加时钟输出，本例无负载。
		.CLKOUT6(),                             // 1 位，附加时钟输出，本例无负载。
		.CLKOUTF(),                             // 1 位，附加时钟输出，本例无负载。
		.CLKOUTFN(),                            // 1 位，附加时钟输出，本例无负载。
		.LOCK(o_locked),                        // 1 位，锁定状态，在业务域同步后使用。
		.DPS_DONE(),                            // 1 位，动态重配置状态，本例不读取。
		.APB_RDATA(),                           // 16 位，动态重配置状态，本例不读取。
		.APB_READY(),                           // 1 位，动态重配置状态，本例不读取。
		.CLKIN1(i_ref_clk),                     // 1 位，本例使用 50 MHz 参考钟。
		.CLKIN2(1'b0),                          // 1 位，备用输入时钟停用。
		.CLKFB(1'b0),                           // 1 位，反馈取内部 CLKOUTF。
		.CLKIN_SEL(1'b0),                       // 1 位，选择 CLKIN1。
		.DPS_CLK(1'b0),                         // 1 位，关闭动态移相。
		.DPS_EN(1'b0),                          // 1 位，关闭动态移相。
		.DPS_DIR(1'b0),                         // 1 位，关闭动态移相。
		.CLKOUT0_SYN(1'b0),                     // 1 位，输出同步控制固定无效。
		.CLKOUT1_SYN(1'b0),                     // 1 位，输出同步控制固定无效。
		.CLKOUT2_SYN(1'b0),                     // 1 位，输出同步控制固定无效。
		.CLKOUT3_SYN(1'b0),                     // 1 位，输出同步控制固定无效。
		.CLKOUT4_SYN(1'b0),                     // 1 位，输出同步控制固定无效。
		.CLKOUT5_SYN(1'b0),                     // 1 位，输出同步控制固定无效。
		.CLKOUT6_SYN(1'b0),                     // 1 位，输出同步控制固定无效。
		.CLKOUTF_SYN(1'b0),                     // 1 位，输出同步控制固定无效。
		.PLL_PWD(1'b0),                         // 1 位，保持 PLL 工作。
		.RST(i_reset),                          // 1 位，高有效复位。
		.APB_CLK(1'b0),                         // 1 位，关闭 APB 配置访问。
		.APB_RST_N(1'b1),                       // 1 位，APB 复位无效。
		.APB_ADDR(5'b0),                        // 5 位，关闭 APB 配置访问。
		.APB_SEL(1'b0),                         // 1 位，关闭 APB 配置访问。
		.APB_EN(1'b0),                          // 1 位，关闭 APB 配置访问。
		.APB_WRITE(1'b0),                       // 1 位，关闭 APB 配置访问。
		.APB_WDATA(16'b0)                       // 16 位，关闭 APB 配置访问。
	);
endmodule
```

## 输入与预期

输入周期 20 ns，先复位再释放，等 LOCK 拉高后测量多个完整输出周期，应为 10 ns。图示稳态频率比，启动期间不使用输出做业务采样。

![本例时序](gtp_gpll-timing.svg) · [时序图源文件](gtp_gpll-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_GPLL.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)
