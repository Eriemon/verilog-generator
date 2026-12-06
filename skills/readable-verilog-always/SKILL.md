---
name: readable-verilog-always
description: Use when writing, splitting or reviewing Verilog always blocks, including clocked register updates, reset and enable priority, and combinational assignment coverage.
metadata:
  version: "v1.0.1"
---

# always 块

1. **确定触发与写入对象。** 对每块列出事件、实际左值、复位值、使能和同拍优先级。区分边沿触发的时序块、组合块和有意锁存。同一模块可包含多个时序块。
2. **时序块优先只写一个寄存器。** 同一寄存器在复位、使能、保持分支的重复写入或不同位段写入算一个目标。`{a,b} <= data;` 写入两个独立目标。一个数组的不同索引按同一声明计；另查同址写冲突。时序更新用非阻塞赋值，每个目标核对所有驱动源。
3. **按原采样关系拆块。** 例如 `a <= d; b <= a;` 分成两个同沿块后，第二块仍采样旧的 `a`。各自保留原复位极性、同步或异步方式、使能和优先级。原来依赖阻塞赋值顺序、task 副作用或 RAM 推断模板时，先查清依赖，对照逐拍结果再改。
4. **组合块检查每条路径。** 使用 `always @(*)` 和阻塞赋值。允许同一组合块计算多个相关结果；用入口默认值和完整分支覆盖各目标。有意锁存要记录使能及保持条件。状态转移按[状态机](../readable-verilog-fsm/SKILL.md)单独处理。

## Verilog 示例

以下是模块体片段。`selected_byte`、`reg_sample` 和输出 `o_previous` 均声明为 8 位 `reg`。组合块选择输入字节，两个时序块分别保存当前样本和上一次采样值。

```verilog
	//-----------------字节选择-----------------//
	// 默认选低字节，i_high 有效时改选高字节。
	always@(*)begin
		selected_byte = i_data[7:0];
		if(i_high)selected_byte = i_data[15:8];
	end

	//----------------采样流水线----------------//
	// 同步复位优先；有使能时采入所选字节。
	always@(posedge i_clk)begin
		if(i_rst)reg_sample <= 8'h00;
		else if(i_enable)reg_sample <= selected_byte;
	end

	// 同步复位优先；有使能时输出本沿之前保存的样本。
	always@(posedge i_clk)begin
		if(i_rst)o_previous <= 8'h00;
		else if(i_enable)o_previous <= reg_sample;
	end
```

若连续两个上升沿都使能，分别采入 A、B，则第二个沿后 `reg_sample` 为 B，`o_previous` 为 A。撤销使能时两者保持；上升沿遇到复位时两者清零。

运行 `python -m verilog_generator review <RTL文件>`。`always.multiple_registers` 报告时序块位置及写入对象，`reg.multiple_drivers` 报告不同过程对同一变量的重叠写入。对多目标建议按实际依赖决定是否拆分；采样关系或 RAM 推断要求同块时可保留。不同过程重叠驱动同一寄存器须修复。按[验证](../readable-verilog-verify/SKILL.md)回放复位、使能、停顿和连续更新，对照首个受影响的输出拍。
