---
name: readable-verilog-fsm
description: Use when specifying, generating, editing or reviewing a Verilog finite-state machine, its state transitions, illegal-state recovery or cycle-visible outputs.
metadata:
  version: "v1.0.2"
---

# 状态机

**规格与模型。** 从复位状态开始列转移表。每行写明当前状态、按优先级排列的条件、次态、输出动作和观察拍。分别写出等待、自环、竞争条件及非法编码的恢复目标。区分进入某状态的边沿和该状态首次被时序输出采样的边沿。

**实现与编辑。** 使用同宽的 `state_current`、`state_next` 和显式定宽的 `localparam ST_*`。按 v2.0.0 的三段式规则分工。

| 职责 | 实现 |
|---|---|
| 次态判定 | 独立 `always @(*)` 先写 `state_next = state_current;`，再用 `case (state_current)` 译码。只用阻塞赋值写次态。每个状态及 `default` 上方写一行说明，每条转移优先链用最终 `else` 写清保持或去向。`default` 恢复到规格指定的已声明合法状态。 |
| 状态寄存 | 时序块只写 `state_current`。按约定的复位方式用 `<=` 载入初态，在更新沿用 `state_current <= state_next;`。 |
| 状态动作与输出 | 独立实现输出译码或时序动作。每个时序块按[always 块](../readable-verilog-always/SKILL.md)确定写入目标。按转移表区分当前状态、输入事件和已登记的输出，保持接口延迟。 |

## Verilog 示例

空闲时采样 `i_start` 启动事务，运行时采样 `i_finish` 完成事务。完成沿同时回到空闲并置位 `o_done`，下一上升沿清零。两个输入同时为高时，由沿前状态决定执行哪个动作。同步高有效复位优先。 以下为模块体片段，`o_done` 声明为一位输出寄存器。

```verilog
	//-----------------状态编码-----------------//
	// 空闲和运行各占一位。
	localparam [1:0] ST_IDLE = 2'b01;           // 等待启动事件
	localparam [1:0] ST_RUN  = 2'b10;           // 等待完成事件

	//----------------状态机信号----------------//
	// 保存当前状态及下一上升沿将载入的状态。
	reg [1:0] state_current;                    // 当前时钟周期的状态编码
	reg [1:0] state_next;                       // 按当前状态和输入计算的下一状态编码

	//----------------状态机区域----------------//
	// 每个状态只处理本阶段允许的事件。
	always@(*)begin
		state_next = state_current;
		case(state_current)
			// 空闲时等待启动。
			ST_IDLE:begin
				if(i_start)state_next = ST_RUN;
				else state_next = ST_IDLE;
			end
			// 运行时等待完成。
			ST_RUN:begin
				if(i_finish)state_next = ST_IDLE;
				else state_next = ST_RUN;
			end
			// 非法编码在下一上升沿回到空闲。
			default:state_next = ST_IDLE;
		endcase
	end

	// 状态寄存：同步复位优先于正常转移。
	always@(posedge i_clk)begin
		if(i_rst)state_current <= ST_IDLE;
		else state_current <= state_next;
	end

	// 完成脉冲由沿前的运行状态和完成输入共同决定。
	always@(posedge i_clk)begin
		if(i_rst)o_done <= 1'b0;
		else o_done <= (state_current == ST_RUN) && i_finish;
	end
```

**审查与验收。** 从复位入口遍历转移表，逐项核对可达性、退出条件及有意保持的终态。沿实际转移边核对编码翻转。v2.0.0 的检查口径为单个 FSM 最多 40 个状态，one-hot 每条边至多翻转两位，其他编码以一位为目标；与既定编码冲突时记录具体边和原因。已有 RTL 保留外部依赖的名称、编码和时序，重构前记录对拍基线。

运行 `python -m verilog_generator review <RTL文件>` 获取可定位的候选。脚本核对可识别的过程分工、次态赋值及默认恢复；可达性、优先级和输出拍序仍按表核对。将复位、各转移、同时满足两个条件及非法恢复的预期拍交给[验证](../readable-verilog-verify/SKILL.md)。未覆盖的状态或边在交付时列出。
