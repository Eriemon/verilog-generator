# ECP5 ODDRX1F：单路 DDR 输出

**适用目标**　lattice / ECP5UM5G / ddio。sysIO 按 bank 配置差分和三态；源同步接口另外配置 I/O 寄存器与 DQS 网络。

以 1× gearing 发送两个并行位。ODDRX1F 的并行和输出边沿使用 SCLK；4 位并行的 ODDRX2F 另有 ECLK，替换时要重算时钟，不能只扩展数据总线。

## 用途

把一个周期内的两个并行数据位分别送到输出时钟的两个边沿。适合源同步 DDR 发送端，需要在一根数据线上每周期传两位。

## 端口与参数

| formal | 位数/方向 | 语义 |
|---|---|---|
| D0 | 入 1 | 该组第一个发送位 |
| D1 | 入 1 | 同组第二个发送位 |
| SCLK | 入 1 | 输出时钟，每周期两个发送边沿 |
| RST | 入 1 | 输出 DDR 单元复位 |
| Q | 出 1 | 接输出缓冲或允许的 I/O 延迟路径 |

## 接线与时序

把一组数据在并行采样沿之前准备好。约定外部按先 D0 后 D1 解码时，应将外部第一位映射给 D0。复位期间的起始延迟应以对应器件仿真模型确定。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: ODDRX1F
// Module Name: oddrx1f_example
// Description: Uses ODDRX1F for double-data-rate I/O.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: ODDRX1F.md
// Dependencies: ODDRX1F
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: ODDRX1F
// 模块名称: oddrx1f_example
// 模块说明: 把一个周期内的两个并行数据位分别送到输出时钟的两个边沿。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: ODDRX1F.md
// 依赖文件: ODDRX1F
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module oddrx1f_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // SCLK：双沿发送用的并行时钟
	input wire i_reset,                         // RST：复位输出 DDR 单元
	input wire i_first_bit,                     // D0：本组先发送的位

	//---------------双沿数据接口---------------//
	input wire i_second_bit,                    // D1：同组后发送的位
	output wire o_serial_q                      // Q：在 SCLK 两个边沿更新的串行输出
);

	//--------------模块实例化区域--------------//
	// 同一个并行字的两位由一只 I/O 单元发出。
	ODDRX1F u_lane(
		.SCLK(i_clk),                           // 1 位，双沿发送用的并行时钟。
		.RST(i_reset),                          // 1 位，复位输出 DDR 单元。
		.D0(i_first_bit),                       // 1 位，本组先发送的位。
		.D1(i_second_bit),                      // 1 位，同组后发送的位。
		.Q(o_serial_q)                          // 1 位，在 SCLK 两个边沿更新的串行输出。
	);
endmodule
```

## 输入与预期

![本例时序](oddrx1f-timing.svg)

[WaveDrom 源文件](oddrx1f-timing.json)

已退出复位并进入稳定输出，两个并行输入保持相反。观察连续四个输出边沿后的稳定值。

保持 D0=1、D1=0 检查 Q 持续交替；再连续发送 (0,1)、(1,1)，按已测定字边界应得到 0,1,1,1。若全 0/全 1 都正常而此用例失败，应优先检查位序和采样相位。

[Lattice ECP5 高速 I/O §8.9](https://www.latticesemi.com/-/media/LatticeSemi/Documents/ApplicationNotes/EH/FPGA-TN-02035-1-3-ECP5-ECP5-5G-HighSpeed-IO-Interface.ashx?document_id=50467#page=70)

### 本系列依据

- [ECP5 器件资源矩阵](https://www.latticesemi.com/Products/FPGAandCPLD/ECP5)
- [ECP5 存储与 FIFO_DC 指南](https://media.latticesemi.com/-/media/LatticeSemi/Documents/ApplicationNotes/EH/FPGA-TN-02204-1-6-ECP5-and-ECP5-5G-Memory-Usage-Guide.ashx?document_id=50466)
- [GitHub · Yosys ECP5 硬块声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/lattice/cells_bb_ecp5.v)
