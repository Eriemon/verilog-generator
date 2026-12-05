# EG_PHY_BRAM：Eagle 双口块 RAM 的 1 位模式

**适用目标**　anlogic / SALEAGLE EG4 / bram。9K/32K eRAM；Yosys Eagle 黑盒列有 `EG_PHY_BRAM`、`EG_PHY_BRAM32K`，实例参数以本机 TD 声明为准。

EG4/Eagle 库。为清楚展示物理地址，例子取 DP8K 模式、A/B 均为 1 位、上升沿访问和无额外输出寄存，组成 8192×1 双口存储。EG_PHY_BRAM32K 的端口和模式需另查。

## 用途

指定使用 Eagle 的物理块 RAM。例中的窄字组织适合保存可按位寻址的标志表，A 口更新一个标志时，B 口可查询另一地址。

## 端口与参数

| formal/参数 | 类型 | 用法 |
|---|---|---|
| MODE、DATA_WIDTH_A、DATA_WIDTH_B | 字符串 | DP8K、"1"、"1"；按模板用字符串 |
| addra、addrb | 入，各 13 | 本例字地址直接对应 13 位物理地址；9 位模式有专门的地址适配 |
| dia、dib、doa、dob | 各 9 位 | 1 位模式读最低位，例子复制输入填充物理数据总线 |
| clka/cea/wea、clkb/ceb/web | 各 1 位 | A 口用于写，B 口只读 |
| csa、csb | 各 3 位 | 采用映射模板的 111 片选 |
| ocea/oceb、rsta/rstb | 各 1 位 | 输出使能固定 1，示例不复位输出 |

## 接线与时序

模块名大写、formal 小写。这里双口使用同一时钟，避免跨域假设。设置两个端口的 REGMODE 为 NOREG；换到时钟反相或输出寄存模式须调整采样。

对照图表时，示例包装层用 `i_`、`o_`、`io_` 标明端口方向。其中`dout` 对应 `o_read_data`。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: EG_PHY_BRAM
// Module Name: eg_phy_bram_example
// Description: Uses EG_PHY_BRAM for block RAM access.
// Simulations: See the stimulus and expected behavior in this guide.
// Referrences: EG_PHY_BRAM.md
// Dependencies: EG_PHY_BRAM
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: EG_PHY_BRAM
// 模块名称: eg_phy_bram_example
// 模块说明: 指定使用 Eagle 的物理块 RAM。
// 仿真工程: 见本页示例行为与验收说明。
// 参考资料: EG_PHY_BRAM.md
// 依赖文件: EG_PHY_BRAM
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module eg_phy_bram_example
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // clka：A 写端上升沿时钟

	//----------------存储器访问----------------//
	input wire i_write_enable,                  // wea：高有效，接受本拍写入

	//------------------写端口------------------//
	input wire [12:0] i_waddr,                  // addra：1 位组织时 13 位字地址直接选位

	//------------------读端口------------------//
	input wire [12:0] i_raddr,                  // addrb：13 位读地址，测试时避开正在写的字

	//----------------存储器访问----------------//
	input wire i_write_data,                    // 存储器写入数据
	output wire o_read_data                     // 存储器读出值
);

	//-----------------其他信号-----------------//
	// 用 A 写、B 读，相同地址不在同一沿写读。
	wire [8:0] read_word;                       // 包含用户所读位的物理数据字

	//--------------模块实例化区域--------------//
	// EG_PHY_BRAM：指定使用 Eagle 的物理块 RAM。
	EG_PHY_BRAM #(
		.MODE("DP8K"),                          // 参数，选 DP8K 双口物理模式。
		.DATA_WIDTH_A("1"),                     // 参数，A 口配置为 1 位，参数使用字符串。
		.DATA_WIDTH_B("1"),                     // 参数，B 口同样按 1 位读取。
		.REGMODE_A("NOREG"),                    // 参数，A 口省去额外输出寄存器。
		.REGMODE_B("NOREG")                     // 参数，B 口读出没有额外输出寄存级。
	)u_bits(
		.clka(i_clk),                           // 1 位，A 写端上升沿时钟。
		.cea(1'b1),                             // 1 位，写端访问常开，具体写入由 wea 控制。
		.csa(3'b111),                           // 3 位，使能本块的片选编码。
		.wea(i_write_enable),                   // 1 位，高有效，接受本拍写入。
		.addra(i_waddr),                        // 13 位，1 位组织时 13 位字地址直接选位。
		.dia({9{i_write_data}}),                // 9 位，复制输入位填充 9 位物理总线。
		.ocea(1'b1),                            // 1 位，A 口输出寄存器使能固定高。
		.rsta(1'b0),                            // 1 位，A 口读输出复位固定无效。
		.doa(),                                 // 9 位，A 口专用于写，未消费的读数据留空。
		.clkb(i_clk),                           // 1 位，B 读端与写端共用本例时钟。
		.ceb(1'b1),                             // 1 位，B 口连续读取。
		.csb(3'b111),                           // 3 位，选中同一存储块的 B 端口。
		.web(1'b0),                             // 1 位，固定为 0，B 口只读。
		.addrb(i_raddr),                        // 13 位，13 位读地址，测试时避开正在写的字。
		.dib(9'b0),                             // 9 位，只读端的 9 位写数据固定为零。
		.oceb(1'b1),                            // 1 位，B 口输出寄存器使能固定高。
		.rstb(1'b0),                            // 1 位，B 口读输出复位固定无效。
		.dob(read_word)                         // 9 位，9 位物理读口，1 位模式使用最低位。
	);

	//---------------输出信号连线---------------//
	// 从物理读口取出最低位。
	assign o_read_data = read_word[0];
endmodule
```

## 输入与预期

![本例时序](eg_phy_bram-timing.svg)

[WaveDrom 源文件](eg_phy_bram-timing.json)

共钟读写，先写地址 0、1，再在不写同址时读回。读结果在有效读沿后观察。

写地址 0、1、8191 为 1、0、1，随后读 1、8191、0，应为 0、1、1。这样可发现地址截断和深度错误。Yosys eagle_bb.v 只有黑盒声明，只能校验例化；验证数据要加载 TD 对应仿真模型。

[安路 EG4 选型](https://www.anlogic.com/product/fpga/saleagle/eg4) · [GitHub · Eagle 声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/anlogic/eagle_bb.v) · [GitHub · 地址与片选映射](https://github.com/YosysHQ/yosys/blob/main/techlibs/anlogic/brams_map.v)

### 本系列依据

- [EG4 系列选型表](https://www.anlogic.com/product/fpga/saleagle/eg4)
- [GitHub · Yosys Eagle 黑盒声明](https://github.com/YosysHQ/yosys/blob/main/techlibs/anlogic/eagle_bb.v)
