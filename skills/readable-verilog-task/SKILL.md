---
name: readable-verilog-task
description: Use for declaring, calling or reviewing Verilog tasks, including argument directions, local variables, timing controls, synthesis and testbench use.
metadata:
  version: "v1.0.1"
---

# task 块

在声明前说明任务的动作、输入、写回对象及完成条件。任务头和名称同一行；形参、局部声明和过程语句逐级缩进，`endtask` 与声明对齐。按[分类规则](../readable-verilog-classify/SKILL.md)组织 `reg`、`integer`、`real`；分支及循环遵守[过程语句规则](../readable-verilog-compact/SKILL.md)。按实际调用过程核对阻塞与非阻塞赋值的采样和写回时刻。

核对 `input`、`output`、`inout` 的方向、位宽和符号，区分返回时复制给实参的值与直接写入外部对象的副作用。声明 `automatic` 时各调用拥有独立局部存储；并发调用静态任务时核对共享形参及局部变量。

以下为测试台任务。时钟由所在模块提供，调用者在返回时取得两次上升沿的时间差。

```verilog
// 跨两个采样沿测量周期，按当前模块的时间单位写回。
task automatic measure_period;
	//-----------------任务输出-----------------//
	output real period;                         // 返回两个上升沿之间的时间差

	//-----------------实数变量-----------------//
	// 保存本次调用观察到的首沿时间。
	real first_edge;                            // 用于求差的第一个采样沿时刻
	begin
		@(posedge clk);
		first_edge = $realtime;
		@(posedge clk);
		period = $realtime - first_edge;
	end
endtask
```

可综合 RTL 中尽量避免大量相互耦合的任务与函数。沿调用顺序追踪实际读写和组合依赖，核对寄存边界与最长路径。测试台可按需用任务组织激励、等待和检查，不受上述组合深度建议约束；含 `@`、`wait` 或延迟的任务应说明采样事件、返回时刻和适用的超时条件。
