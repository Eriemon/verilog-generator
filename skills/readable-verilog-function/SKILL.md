---
name: readable-verilog-function
description: Use for declaring, calling or reviewing Verilog functions, including local declarations, return assignment, combinational depth and testbench helpers.
metadata:
  version: "v1.0.0"
---

# function 块

在声明前说明函数的输入、返回值及关键位宽或符号约定。函数头和名称同一行；形参、局部声明和语句依作用域逐级缩进，`endfunction` 与声明对齐。按[分类规则](../readable-verilog-classify/SKILL.md)组织 `reg`、`integer`、`real`；`if`、`case`、`for` 遵守[过程语句规则](../readable-verilog-compact/SKILL.md)。

Verilog-2001 函数至少有一个输入，通过给函数名赋值返回结果。所有返回路径须有定义。函数在当前仿真时刻完成，不含延迟、事件等待或任务调用。声明 `automatic` 时按调用分配局部变量；核对调用之间是否依赖共享状态。

```verilog
// 返回最低位；输入位的未知值保留到结果。
function low_bit;
	//-----------------函数输入-----------------//
	input [7:0] value;                          // 按原位序取第零位
	begin
		low_bit = value[0];
	end
endfunction
```

在可综合 RTL 中，追踪输入、函数调用和消费者之间的组合路径。尽量避免大量相互依赖、嵌套调用的函数与任务；拆成多个子程序本身不会缩短组合路径。只在延迟契约允许时用[流水级](../readable-verilog-pipeline/SKILL.md)切断长路径。测试台可按建模和检查需要组合调用，仍须遵守函数的语言时序限制。
