---
name: readable-verilog-generate-block
description: Use when writing or reviewing Verilog generate-for, generate-if or generate-case constructs, their genvar indices, named hierarchy, comments and nested layout.
metadata:
  version: "v1.0.1"
---

# Verilog `generate` 展开块

先确认展开条件、索引范围、每个副本负责的实例或位段。用常量表达式控制 generate 的 `for`、`if` 和 `case`。`genvar` 只参与展开。给循环产生的作用域命名；既有层次路径保留原名。开头写作 `begin:标签`，下一行开始块内容，每层增加一级 Tab。

在 `genvar` 前说明索引对应什么，在生成条件或循环前说明启用条件、生成数量或映射规则。块内的声明、实例、`assign`、`always` 沿用[功能分组](../readable-verilog-classify/SKILL.md)和[过程注释](../readable-verilog-always/SKILL.md)。区域标题、组说明与首个成员同缩进；每个过程另写触发及更新原因。

```verilog
//-----------------生成索引-----------------//
// 展开索引与向量位号一一对应。
genvar gi;                                  // 每个生成副本对应一个输出位

//-----------------生成区域-----------------//
generate
	// 每个副本只驱动输出的对应一位。
	for(gi = 0; gi < C_WIDTH; gi = gi + 1)begin:g_bit
		//---------------输出信号连线---------------//
		// 使能对所有位生效，各位独立组合连接。
		assign o_data[gi] = i_enable && i_data[gi];
	end
endgenerate
```

对照参数边界核对副本数、零次展开、首末索引、位段重叠和遗漏驱动。条件分支还要核对被选分支的层次引用。使用[排版](../readable-verilog-format/SKILL.md)预览后再做展开检查。
