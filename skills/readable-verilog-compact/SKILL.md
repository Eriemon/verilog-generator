---
name: readable-verilog-compact
description: Use whenever writing or revising Verilog RTL or testbenches, including if/else chains, case items, task calls, loop bodies and nested control flow.
---

# Verilog 过程语句紧凑写法

开始撰写或修改 Verilog 时与主责技能同轮读取。逐个检查过程体，将每个分支、case 项或循环体的直接子语句按语法计数。只有一条赋值、task 调用或系统任务调用的普通无名块可以省去包装，条件与受控语句写在同一行。任一分支有两条以上语句，该分支保留 `begin/end`，其他分支可以独立收紧。保留 `always` 的外层块、具名块、局部声明、属性、宏边界和依附于块的注释。

**普通条件链。** 同样适用于组合逻辑、时序逻辑、task/function 内的过程和测试台。`else begin if (…) … end` 只有在该块仅含这个 `if`、去块后所有 `else` 仍与原来的 `if` 配对时，才展开为 `else if`。保留判定顺序、四态下的未命中路径、调用次数及副作用。两个独立的 `if` 仍可同拍执行。

```verilog
// 测试台：前两臂各调用一次 task，最后一臂还要登记应答数。
if(i_abort)cancel_transfer;
else if(i_retry)retry_transfer;
else begin
	record_response(i_data);
	response_count = response_count + 1;
end
```

**case 与循环。** 简单 case 项可以写为 `ST_READ:read_word;`。逐项保留标签顺序、匹配类型和 default 行为。过程循环如 `for(i = 0; i < 8; i = i + 1)check_lane(i);`、`repeat(2)sample_bus;` 和 `while(has_data)read_word;` 也按循环体的语句数处理。保留循环边界、迭代条件、时序控制和采样次数。generate 循环的命名层次仍按原结构处理。

**时序赋值。** 两个分支各写一次片选寄存器，可以直接收紧。

```verilog
always@(posedge i_clk)begin
	if(!i_rst_n)reg_cs_n <= 1'b1;
	else reg_cs_n <= (state_next == ST_IDLE) || (state_next == ST_RESP);
end
```

**嵌套使能。** 外层命中后，即使内层条件为假，也已经跳过外层的其他分支。下例保留空闲分支的块，让最后的 `else if` 仍与外层条件配对。

```verilog
always@(posedge i_clk)begin
	if(!i_rst_n)reg_sclk <= 1'b0;
	else if(state_current == ST_IDLE)begin
		if(i_cmd_valid)reg_sclk <= i_cfg_cpol;
	end else if(edge_pulse)reg_sclk <= ~reg_sclk;
end
```

复位释放、空闲、命令无效且 `edge_pulse=1` 时，原块保持时钟。若直接把空闲与命令有效合成首个条件，尾部分支会翻转时钟。只有证明每条落选路径（含 X/Z）行为相同，才可展平。对于两层均无 `else` 的 `if(A)begin if(B)q <= d; end`，若 A、B 均为无副作用的判断，可写为 `if((A) && (B))q <= d;`。

**状态机。** 保留次态默认值、每个状态的说明和显式保持。状态项里有条件选择时保留该项的块，单赋值的 `default` 可直接跟在冒号后。

```verilog
always@(*)begin
	state_next = state_current;
	case(state_current)
		// 空闲时等待命令。
		ST_IDLE:begin
			if(i_cmd_valid)state_next = ST_SETUP;
			else state_next = ST_IDLE;
		end
		// 片选建立期结束后开始传输。
		ST_SETUP:begin
			if(half_last)state_next = ST_ACTIVE;
			else state_next = ST_SETUP;
		end
		// 末位的尾沿结束传输。
		ST_ACTIVE:begin
			if(edge_trail && bit_last)state_next = ST_HOLD;
			else state_next = ST_ACTIVE;
		end
		// 片选保持期结束后发出应答。
		ST_HOLD:begin
			if(half_last)state_next = ST_RESP;
			else state_next = ST_HOLD;
		end
		// 应答被接收后回到空闲。
		ST_RESP:begin
			if(i_rsp_ready)state_next = ST_IDLE;
			else state_next = ST_RESP;
		end
		// 非法编码恢复为空闲。
		default:state_next = ST_IDLE;
	endcase
end
```

交付前重新解析并核对每个 `else` 的归属。对改变条件结构的候选，比较更新与保持路径，覆盖外层真而内层假、竞争输入和未知值。仅需缩短版式时保留逻辑分支；合并不同分支体属于[分支化简](../readable-verilog-branch-simplify/SKILL.md)。
