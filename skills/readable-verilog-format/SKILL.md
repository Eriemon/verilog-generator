---
name: readable-verilog-format
description: Use when previewing a formatting diff or applying the project's deterministic layout to a Verilog file, including post-generation and post-edit formatting.
---

# 脚本排版

## 预览与写回

1. 确认源码编码。工具读取 UTF-8（可带 BOM）；GBK/GB18030 先在临时 UTF-8 副本预览，避免损失字符。
2. 使用工程规格时传 `--spec`，让区域标题遵从 `comment_language`。先看 diff，确认候选保持作者结构后再写回。

```powershell
& $py -m verilog_generator format $rtl --spec $spec
& $py -m verilog_generator format $rtl --spec $spec --write
& $py -m verilog_generator format $rtl --spec $spec --check-regions
```

3. `--check-regions` 返回原件行号与规则。`--regions-only` 可预览或写回区域注释。对 `region.order` 或 `region.owner`，只读所报行及相邻声明，核对依赖后局部移动声明组或修正标题，保留过程体。复查该文件并续跑 dispatch。归属有歧义时交[审查](../readable-verilog-review/SKILL.md)。[版式与功能分区](../readable-verilog-generate/references/interface-standard.md)

## 核对候选

保持 [RTL 功能分组](../readable-verilog-classify/SKILL.md) 的成员顺序和分组空行，相邻 always 之间留一行。缺少过程用途说明时，由生成或编辑技能对照实际行为补写。

具名实例的参数和端口分别每行一项，沿用原绑定顺序。默认使用下例的紧凑括号。项目要求列对齐时，在规格顶层写 `"align_instance_columns": true`，预览和完整流程共用此选择；单文件可传 `format <文件> --align-instance-columns`。对齐版对参数和端口分别计算左右括号列。

```verilog
	uart_baud_gen #(
		.C_CLK_FREQ(C_CLK_FREQ),
		.C_BAUD_RATE(C_BAUD_RATE)
	)u_baud_gen(
		.i_clk(i_clk),
		.i_rst(i_rst),
		.o_tick16(tick16)
	);
```

同一实例使用 `--align-instance-columns` 时，映射显示为：

```verilog
	uart_baud_gen #(
		.C_CLK_FREQ  (C_CLK_FREQ  ),
		.C_BAUD_RATE (C_BAUD_RATE )
	)u_baud_gen(
		.i_clk    (i_clk  ),
		.i_rst    (i_rst  ),
		.o_tick16 (tick16 )
	);
```

- **版式**：检查 Tab 缩进、空格、空行、括号、`begin/end`、`always@(…)begin`、`end else begin`、case 和 packed range。进制整数字面量的位宽、进制和数字紧连，如 `32'h0000_0000`、`3'd2`、`1'b0`。保留符号标记、大小写、数字分组和 X/Z。普通表达式约 100 列在支持的运算符处折行；长标识符可超宽。清行尾空白，保留末尾换行。
- **模块与接口**：逐模块英中头紧贴对应声明上方，保留版权、依赖、修订和原 timescale；新文件用已确认的时间单位。缺头只生成字段骨架，功能、译文和历史由作者补实。按接口/通道分组，具名参数与端口映射逐行可读。`begin:gen_*` 标签、作用域、属性、公开端口/参数、位置绑定和求值顺序保持原义。
- **区域与注释**：非空区域标题以 46 个显示列居中，两端至少两根横线，奇数左多一根；长标题保留全文。首组说明紧接标题并贴近首个实体，后续组间空一行。前导注释与过程、case item 或实例同缩进，尾注释组内对齐，长句可右移。
- **语义边界**：可将 `reg [7:0] a, b;` 分为两个同宽声明，保留驱动过程和声明初值。保全工具指令、include、块注释、宏续行和层次名；宏说明放在定义上方，无法独立解析的条件段可保留原样。纯排版保持名称。

预览退出 0 也可能有 diff。写回前重新解析候选并检查二次排版稳定性。写回后再预览核对剩余差异；完整设计将最终源清单交[审查](../readable-verilog-review/SKILL.md)，单次排版交付 diff 即可。出现标题叠加、短头被覆盖、映射被压缩或块标签被拆开时保留原版；解析、等价性、稳定性或并发写入检查失败时报告原因。
