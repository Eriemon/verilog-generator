# GTP_ROM256X1

**适用目标**　Pango Titan2 / rom。

256 × 1 异步只读表。每个 INIT 位平面按字地址索引。

## 用途

用逻辑单元保存 256 项、每项 1 位的固定查表结果，地址稳定后直接输出对应值。适合内容随配置确定的标志译码或控制常量表。

## 完整例化

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: GTP_ROM256X1
// Module Name: gtp_rom256x1_example
// Description: Uses GTP_ROM256X1 for ROM lookup.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: GTP_ROM256X1.md
// Dependencies: GTP_ROM256X1
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: GTP_ROM256X1
// 模块名称: gtp_rom256x1_example
// 模块说明: 用逻辑单元保存 256 项、每项 1 位的固定查表结果，地址稳定后直接输出对应值。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: GTP_ROM256X1.md
// 依赖文件: GTP_ROM256X1
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module gtp_rom256x1_example
(
	//---------------只读存储访问---------------//
	output wire o_data,                         // Z：稳定地址对应的常量字
	input wire [7:0] i_addr                     // 本次事务的访问地址
);

	//--------------模块实例化区域--------------//
	// GTP_ROM256X1：用逻辑单元保存 256 项、每项 1 位的固定查表结果，地址稳定后直接输出对应值。
	GTP_ROM256X1 #(
		.INIT(256'h8)                           // 参数，第 0 位数据只在地址 3 置 1。
	)u_core(
		.Z(o_data),                             // 1 位，稳定地址对应的常量字。
		.I0(i_addr[0]),                         // 1 位，字地址第 0 位。
		.I1(i_addr[1]),                         // 1 位，字地址第 1 位。
		.I2(i_addr[2]),                         // 1 位，字地址第 2 位。
		.I3(i_addr[3]),                         // 1 位，字地址第 3 位。
		.I4(i_addr[4]),                         // 1 位，字地址第 4 位。
		.I5(i_addr[5]),                         // 1 位，字地址第 5 位。
		.I6(i_addr[6]),                         // 1 位，字地址第 6 位。
		.I7(i_addr[7])                          // 1 位，字地址第 7 位。
	);
endmodule
```

## 输入与预期

依次选择地址 2、3、4；地址变化后等待组合延迟再比较。

![本例时序](gtp_rom256x1-timing.svg) · [时序图源文件](gtp_rom256x1-timing.json)

端口和参数见 Titan2 综合库中的 `syn/lib/generic/titan2.v`，行为模型为 `arch/vendor/pango/verilog/simulation/GTP_ROM256X1.v`。[厂商 Titan2 手册目录（UG050007）](https://www.pangomicro.com/en/product/titan_family/194.html)
