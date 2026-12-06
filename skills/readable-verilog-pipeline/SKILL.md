---
name: readable-verilog-pipeline
description: Use when a Verilog timing path spans chained assignments, loop iterations, priority branches or wide case muxes and needs register cuts, staged decode or a pipelined reduction.
metadata:
  version: "v1.0.2"
---

# 组合长路径流水化

**定位。** 记录顶层、参数、时钟域、目标周期和原版延迟。有时序报告时，从最差路径的起点沿组合逻辑追到终点，区分逻辑级数、扇出和布线延迟。硬件设计动笔前先识别一拍内的串行依赖和并行资源；默认 review 的 `architecture.procedural_path` 可定位需要复核的 always。需要扩展检查连续赋值组合锥时可运行 `python -m verilog_generator review --architecture-checks <RTL文件>`。沿 `assign`、声明赋值 `wire y = expr;`、组合 always 内的阻塞赋值，以及时钟块寄存器 D 端的右值与选择条件继续追踪。记下重汇合的旁路。节点数、循环次数与分支数仅用于找候选；综合器可能已经平衡、折叠或并行译码。

**确定切分条件。** 写清输入在哪一沿被接受、输出在哪一沿可见、允许增加几拍、能否每拍接受下一笔、何时可以停顿。已有规格已授权的延迟直接采用。若外部可见延迟会超出原约定，先交[规格](../readable-verilog-spec/SKILL.md)确认。沿计数器、累加器、FSM、仲裁和 ready 回路检查反馈：在反馈边上插一拍会让下一次更新读取更旧的状态。固定拍序时，优先尝试在已有寄存边界内平衡逻辑或移动切分点，并核对复位和使能语义。

| 路径 | 如何解耦、打拍 | 必须保留的行为 |
|---|---|---|
| 多条 wire/assign 或过程内算术串接 | 画出同一事务的数据依赖；将可并行的子式放在同一级，在组合延迟接近目标周期的位置寄存部分结果。后级使用同拍寄存的选择位、旁路操作数、地址和标志。 | 逐级核对 signed、扩展和截断位置。避免仅改写为多条 wire，或只在末端加寄存器而留下原来最长的一段。 |
| 展开后很深的 for 循环 | 区分独立迭代、归约和循环携带依赖。独立项可分组并行；可结合的归约改平衡树，在树层之间寄存。按各级中间结果的取值范围确定位宽。按实际时序决定下一处切分。 | 每个加法先扩展操作数。逐轮舍入、饱和、条件退出或读前轮结果的循环须保留顺序；可按连续迭代分段，随部分状态延迟剩余输入。若复用一个运算单元跨拍迭代，重新核对接受间隔。 |
| 长 if/else 优先链 | 按原顺序把相邻分支分组。第一级各组并行计算“是否命中、组内最高优先结果”，寄存后由下一级按组优先级选择。带保持的写入同时传递写使能。 | 多个条件同时成立时仍选最靠前者；保留阻塞赋值依赖、默认保持、X/Z 下的 if 判定。连续独立 if 的最后有效写入可能优先，不能直接套用首命中选择。 |
| 宽 case 译码和大多路选择器 | 可按选择字段分银行，或各组并行产生局部命中和候选数据。将局部结果与银行选择同拍寄存，下一拍选择并提交。 | 普通 case 精确四态匹配；对 casez/casex、重叠标签和表达式标签保留原匹配及首命中顺序。明确 default、未写位段及原有锁存；互斥证据充分时才采用并行 one-hot 合并。 |

**传递事务。** 流水级切分表逐级列出计算、寄存字段、使能和可观察拍。数据、valid、ID、last、错误和写使能要属于同一事务。全局停顿时所有关联级同步保持；独立反压时各级保存占用状态，停顿期间保持输出稳定。若给 ready 反向路径打拍，必须为反压生效前已经接受的数据预留容量。reset/flush 按原优先级清除在途有效位；无效载荷的复位值以规格为准。跨域时沿用原有 CDC 协议。

## 四路优先选择的两级流水示例

请求位 0 的优先级最高，有效事务无命中时输出零。复位释放后，在 `i_ce && i_valid` 为高的时钟上升沿采入事务；若中途没有复位，下一个 `i_ce` 为高的上升沿之后结果可见。连续使能时可每拍接受一笔。

```verilog
// Company: Not specified
// Engineer: Not recorded
// Create Date: Not recorded
// Design Name: priority_pipe
// Module Name: priority_pipe
// Description: Select the highest-priority request over two enabled stages.
// Simulations: tests/verification/test_priority_pipeline.py
// Referrences: SKILL.md
// Dependencies: None
// Version: v3.6.0
// Revision Date: 2026-12-05
// History: v3.6.0: Document the interface and logic of the example.
// 版权归属: 未指定
// 开发人员: 未登记
// 创建日期: 未登记
// 设计名称: priority_pipe
// 模块名称: priority_pipe
// 模块说明: 两级使能流水优先选择请求 0 到 3 的数据，停顿时各级同步保持。
// 仿真工程: tests/verification/test_priority_pipeline.py
// 参考资料: SKILL.md
// 依赖文件: 无
// 当前版本: v3.6.0
// 修订日期: 2026-12-05
// 修订历史: v3.6.0：标注示例接口与逻辑职责。
module priority_pipe
(
	//----------------时钟与控制----------------//
	input wire i_clk,                           // 两级流水均在上升沿更新
	input wire i_rst,                           // 同步高有效复位，优先于 i_ce 清除两级有效位
	input wire i_ce,                            // 全局流水使能；复位释放时，拉低可冻结两级

	//-----------------请求输入-----------------//
	input wire i_valid,                         // 在使能沿采样；为高表示有效输入，为低插入空泡
	input wire [3:0] i_req,                     // 每位对应一路请求；多路命中时从位 0 到位 3 依次选择
	input wire [7:0] i_d0,                      // 请求 0 的数据，命中即优先选用
	input wire [7:0] i_d1,                      // 请求 1 的数据，优先级仅次于请求 0
	input wire [7:0] i_d2,                      // 请求 2 的数据，低优先组内优先选用
	input wire [7:0] i_d3,                      // 请求 3 的数据，前三路均未命中时才可选用

	//-----------------结果输出-----------------//
	output reg o_valid,                         // 标记第二级输出有效；复位沿后为零
	output reg [7:0] o_data                     // o_valid 为高时可用；有效事务无命中时为零
);
	//-----------------组合候选-----------------//
	// 每组产生一个候选字节。
	reg [7:0] high_data;                        // 请求 0、1 的组内候选，仅在高优先组命中时使用
	reg [7:0] low_data;                         // 请求 2、3 的组内候选；两路均未命中时为零

	//----------------流水寄存器----------------//
	// 数据候选与事务有效位在同一使能沿采样。
	reg [16:0] reg_candidates;                  // 同一笔输入的高组命中位 [16]、高组数据 [15:8]、低组数据 [7:0]
	reg reg_valid;                              // 第一级有效位，与 reg_candidates 在同一使能沿采样

	//--------------优先选择流水线--------------//
	// 两组并行译码，先在组内选数据。高组未命中时，第二级会忽略 high_data。
	always@(*)begin
		if(i_req[0])high_data = i_d0;
		else high_data = i_d1;
		if(i_req[2])low_data = i_d2;
		else if(i_req[3])low_data = i_d3;
		else low_data = 8'h00;
	end

	// 第一级把命中位和两路候选一起打拍，避免使用下一笔事务的选择条件。
	always@(posedge i_clk)begin
		if(i_ce)reg_candidates <= {|i_req[1:0], high_data, low_data};
	end

	// 同步复位清除第一级有效位；停顿时保留尚未送出的事务。
	always@(posedge i_clk)begin
		if(i_rst)reg_valid <= 1'b0;
		else if(i_ce)reg_valid <= i_valid;
	end

	// 第二级采样沿前的 reg_valid，使 o_valid 与本次组间选择的结果同拍。
	always@(posedge i_clk)begin
		if(i_rst)o_valid <= 1'b0;
		else if(i_ce)o_valid <= reg_valid;
	end

	// 用已寄存的命中位完成组间选择。复位清有效位即可，载荷无须复位。
	always@(posedge i_clk)begin
		if(i_ce)begin
			if(reg_candidates[16])o_data <= reg_candidates[15:8];
			else o_data <= reg_candidates[7:0];
		end
	end
endmodule
```

**验收。** 保存原版和候选。固定延迟按批准的拍差比较；遇停顿或反压，以输入接受、输出提交事件驱动记分板，逐笔比较数据、标志、顺序和数量。覆盖连续输入、空泡、停顿恢复、流水未排空时复位/flush、优先级重叠、无匹配与 X/Z。报告原/新延迟、接受间隔及新增寄存器。用同一器件或工艺库、参数、时钟和约束比较 WNS、关键路径及资源；只有功能仿真时将时序收益记为未测。
