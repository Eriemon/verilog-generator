# 双向管脚：I、O、OE 与高阻回读

**适用目标**　gowin / GW1NSR / io。`IBUF`/`OBUF`/`IOBUF`；DDR I/O 和 IOLOGIC 支持要落实到 bank 和引脚。 下例为接口设计或推断接法，是否能映射取决于该料号和配置。

以下以 AMD IOBUF 和 Gowin IOBUF 为例，用户端仅需 pad、tx、drive、rx。原语接到顶层 inout，内部互连仍用独立的单向信号。其他厂商若使用约束工具生成 I/O，映射其 fabric 侧输入、输出和使能即可。

## 用途

用开漏接法共享一根双向线。发送低电平时主动拉低，发送高电平时释放线路，再从输入端回读由上拉及其他设备共同决定的电平。

## 端口与参数

| 用户信号 | AMD IOBUF | Gowin IOBUF |
|---|---|---|
| pad | IO 双向引脚 | IO 双向引脚 |
| tx | I，fabric 到 pad | I，fabric 到 pad |
| rx | O，pad 到 fabric | O，pad 到 fabric |
| drive=1 时驱动 | T=0 | OEN=0 |

## 接线与时序

推挽口驱动 tx；开漏口将 I 恒置 0，释放代表逻辑 1，板上须有上拉。释放后读取的是实际引脚，可能被另一个器件拉低。接口跨入异步接收域时另外同步。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: bidirectional-pad
// Module Name: iobuf_example
// Description: Uses IOBUF for pin buffering.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: bidirectional-pad.md
// Dependencies: IOBUF
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: bidirectional-pad
// 模块名称: iobuf_example
// 模块说明: 用开漏接法共享一根双向线。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: bidirectional-pad.md
// 依赖文件: IOBUF
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module iobuf_example
(
	//---------------管脚缓冲接口---------------//
	input wire i_drive_low,                     // 请求开漏驱动拉低管脚
	inout wire io_sda,                          // IO：外部双向开漏管脚
	output wire o_sda_in                        // O：回读 pad 的实际电平，含外设拉低
);

	//--------------模块实例化区域--------------//
	// Gowin 开漏示例；使用 AMD IOBUF 时将 .OEN 换成 .T。
	IOBUF u_sda(
		.IO(io_sda),                            // 1 位，外部双向开漏管脚。
		.I(1'b0),                               // 1 位，固定低电平，输出级只会拉低总线。
		.OEN(!i_drive_low),                     // 1 位，高时高阻，故将拉低请求反相后连接。
		.O(o_sda_in)                            // 1 位，回读 pad 的实际电平，含外设拉低。
	);
endmodule
```

## 输入与预期

![本例时序](bidirectional-pad-timing.svg)

[WaveDrom 源文件](bidirectional-pad-timing.json)

板级上拉有效。撤销开漏驱动后，等待引脚达到高电平再读取。

TB 在 pad 上建 pullup 和第二个开漏驱动。双方释放得 1；本端拉低得 0；本端释放而对端继续拉低仍读 0；双方再次释放回到 1。若板上测试始终为 1，查 I/O bank 电压、pad 属性、OE 极性和外部上拉。Gowin 的最终回读行为以厂商仿真库与引脚验证为准。

[AMD IOBUF](https://docs.amd.com/r/en-US/ug953-vivado-7series-libraries/IOBUF) · [Gowin 接口与器件资料](https://www.gowinsemi.com/en/support/search/)

### 本系列依据

- [Gowin B-SRAM 指南](https://www.gowinsemi.com/upload/database_doc/6/document/5b5852bfdb1b1.pdf)
- [GW1N 系列数据手册](https://www.gowinsemi.com/upload/database_doc/1752/document/695567e1b53d5.pdf)
- [GitHub · Yosys Gowin 声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/gowin/cells_sim.v)
