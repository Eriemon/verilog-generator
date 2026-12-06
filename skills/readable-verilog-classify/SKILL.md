---
name: readable-verilog-classify
description: Group Verilog ports, declarations, continuous assignments and processes by function, including integer, real and genvar declarations and nested scopes.
metadata:
  version: "v1.0.2"
---

# 按功能归类 RTL

逐模块、逐 generate 作用域阅读实际声明、驱动、读者以及规格。先按[模块布局](../readable-verilog-rtl-implement/references/interface-standard.md)区分声明、连续赋值和过程，再在各区域内把同一职责的实体连续放置。根据时钟域、接口、数据通道、状态或流水级判定职责。一个 `reg` 也可能是组合译码结果，判断依据是实际驱动。按数据流或使用顺序排列同组实体。

| 对象 | 归组做法 |
|---|---|
| 模块端口 | 按当前模块的接口、时钟域和事务边界划组。同一事务的数据、控制与握手信号归在一起，即使方向不同。每组首个端口前写独立区域标题，组间空一行；尾注说明各端口的用途。已有位置绑定按原顺序就地划组。 |
| reg 声明 | 分开计数/分频、状态寄存、输入同步、采样历史、移位/缓存、输出标志等本设计实际存在的职责。每个信号单独声明，同一组内连续书写，换组空一行并写组说明。 |
| integer、real | 按用途分别声明循环下标、整数统计量、实数测量值或阈值，每个名字独占一行。说明范围或单位；作用域取实际使用它的模块、命名块、函数或任务。可综合数据通路要明确整数的位宽和符号；运行时实数运算通常用于 TB 或行为模型。 |
| genvar | 放在使用它的展开作用域，注释说明索引与生成实例或位段的对应关系。见[`generate` 展开块](../readable-verilog-generate-block/SKILL.md)。 |
| wire 声明 | 区分子模块连线、组合译码、边沿或握手事件、输出连接等；同一事务的数据和有效条件放在同一功能组。带初值的 net 声明同时承担连续驱动，移动前核对名字解析和位宽依赖。 |
| assign | 按共同职责划分连续赋值，如计数条件、数据选择或读出映射。每组第一条 `assign` 正上方用独占一行的 `//` 说明这一组计算或连接什么。同组语句连续书写，上游条件在前、派生结果在后；换组空一行并写新的说明。区域标题和行尾注释不能代替组说明。 |
| always | 同一职责、同一时钟域的过程相邻；各块前保留一行空行和紧贴本块的独立用途注释。功能组的第一块紧接区域标题和组说明。组间空一行并用组说明标出职责变化。 |

**每个 always 单独解释。** 注释写在 `always` 或其属性正上方，用当前工程的注释语言说明更新的对象、触发条件和可观察作用。组合过程说明默认值及覆盖条件。组名不能代替各块说明。先查驱动和读者再落笔；仅凭命名无法确定设计意图时，给出位置并回到规格核对。

时序过程优先按[寄存器写入目标分组](../readable-verilog-always/SKILL.md)。

### 分组示例

端口按接口分区，同一握手的输入与输出放在一起。信号尾注 `//` 的第一根斜杠与所属区域标题末尾 `//` 的第一根斜杠对齐。按显示列补空格，中文宽字符占两列，Tab 按四列制表位展开。独占一行的组说明仍与下一条语句同缩进。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: sample_register
// Module Name: sample_register
// Description: Capture an accepted sample and expose its parity.
// Simulations: tests/verification/test_tool_results.py
// Referrences: SKILL.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: sample_register
// 模块名称: sample_register
// 模块说明: 按使能与有效握手保存样本，输出保存值与奇偶校验位。
// 仿真工程: tests/verification/test_tool_results.py
// 参考资料: SKILL.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module sample_register
(
	//----------------时钟与复位----------------//
	input wire i_clk,                           // 采样时钟
	input wire i_rst_n,                         // 低有效同步复位

	//-----------------采样接口-----------------//
	input wire i_valid,                         // 输入数据有效
	input wire [7:0] i_data,                    // 待采样数据
	output wire o_ready,                        // 本拍允许接受输入

	//--------------采样控制与读出--------------//
	input wire i_enable,                        // 采样使能
	output wire [7:0] o_data,                   // 已保存的数据
	output wire o_parity                        // 已保存数据的异或校验位
);

	//----------------寄存器信号----------------//
	// 保存最近一次被接受的数据。
	reg [7:0] reg_sample;                       // 最近一次握手接受的样本

	//-----------------其他信号-----------------//
	// 双方同时就绪时接受本拍输入。
	wire sample_taken;                          // 输入有效且读出侧允许接受

	//---------------其他信号连线---------------//
	// 采样条件：数据有效且本拍允许接收。
	assign sample_taken = i_valid && o_ready;

	//---------------输出信号连线---------------//
	// 输入握手：把当前采样许可反馈给发送端。
	assign o_ready = i_enable;

	// 读出映射：数据与校验位都取自同一份寄存值。
	assign o_data = reg_sample;
	assign o_parity = ^reg_sample;

	//-------------主要任务处理区域-------------//
	// 复位清空采样值；只在接受输入的时钟沿更新。
	always@(posedge i_clk)begin
		if(!i_rst_n)reg_sample <= 8'd0;
		else if(sample_taken)reg_sample <= i_data;
	end
endmodule
```

测试台中的整数统计与实数测量也按用途划组。以下时间差以测试台的时间单位表示。

```verilog
//-----------------整数变量-----------------//
// 本轮已核对的样本数。
integer checked_count;                      // 本轮完成核对的样本个数

//-----------------实数变量-----------------//
// 相邻采样沿的时间测量。
real previous_time;                         // 上次采样沿的仿真时刻
real elapsed_time;                          // 相邻采样沿的间隔，单位为当前模块时间单位
```

**编辑与验收。** 在原作用域内移动完整实体，绑定其前导注释、属性和尾注。遇到宏分支、声明初值依赖、隐式 net、重叠驱动或阻塞赋值竞争，保留相关顺序，用就地注释和空行划组。不得为归类合并 always、拆改敏感表、改外部接口顺序或插入寄存器。用 [format](../readable-verilog-format/SKILL.md) 预览，逐块检查空行和注释归属，再运行 [review](../readable-verilog-review/SKILL.md)。`always.missing_comment` 定位缺少独立说明的过程；说明是否准确和同组职责是否一致，由主责对照源码及规格复核。
