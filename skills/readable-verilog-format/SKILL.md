---
name: readable-verilog-format
description: Use when previewing a formatting diff or applying the project's deterministic layout to a Verilog file, including post-generation and post-edit formatting.
metadata:
  version: "v1.0.8"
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

3. 跨文件例化时，按当前工程的源码清单为每个定义文件重复传 `--source`，例如 `python -m verilog_generator format parent.v --source child.v`。预览和写回使用相同清单，只改目标文件。同文件内的定义自动识别。
4. `--check-regions` 返回原件行号与规则。`--regions-only` 可预览或写回区域注释。对 `region.order` 或 `region.owner`，只读所报行及相邻声明，核对依赖后局部移动声明组或修正标题，保留过程体。复查该文件并续跑 dispatch。归属有歧义时交[审查](../readable-verilog-review/SKILL.md)。[版式与功能分区](../readable-verilog-rtl-implement/references/interface-standard.md)

## 风格转换

```powershell
& $py -m verilog_generator format $rtl --style compact --write
& $py -m verilog_generator format $rtl --style relaxed --write
```

去掉 `--write` 仅预览。独立调用默认 compact，调度时传当前任务的 `code_style`。两种风格都保留运算、控制结构、分组空行和注释。跨文件沿用相同的 `--source` 清单。

- 紧凑版用 `wire [0:0] valid;`、`reg [7:0] data;`。宽松版写为 `wire    [1       - 1 : 0] valid;`、`reg     [8       - 1 : 0] data;`。普通单比特端口、wire 和 reg 显式声明一位。已有标量会成为一位向量，写回前核对外部接口约束和调用方。
- 宽松版仅对齐接口、信号声明、参数定义及具名实例。位宽项最少预留八列，同组按最长项扩展。参数名与等号、连接括号和尾注分组对齐。长声明将本组注释一起右移。
- 只在声明中转换零基降序的简单十进制宽度。保留参数表达式、非零下界、升序范围、未打包维度和使用处的位选。无显式范围的参数、integer、time、real 和 genvar 不补位宽。宏依赖区沿用保护规则。

## 核对候选

二元运算符与右操作数的左括号之间留一个空格，如 `base + (stage < REMAINDER ? 1:0)`。一元运算保持紧凑，如 `-(a + b)`、`&(a | b)`。赋值、调用、实例映射和控制语句沿用各自的括号规则。

保持 [RTL 功能分组](../readable-verilog-classify/SKILL.md) 的成员顺序和分组空行，相邻 always 之间留一行。缺少过程用途说明时，由 RTL 实现或编辑技能对照实际行为补写。

端口表内每组首项也要有区域标题。格式化器按原序补出可识别的时钟复位、接口和共同命名的通道。实现或编辑时应按规格细分业务接口，并用实际职责替换笼统的“用户接口”。

具名实例的参数和端口分别每行一项，沿用原绑定顺序。紧凑版默认使用紧凑括号。规格顶层设置 `"align_instance_columns": true` 或单文件传 `--align-instance-columns` 时，参数和端口分别对齐左右括号。

具名端口缺少尾注时，从唯一的子模块定义复制方向、声明位范围和用途，如 `// input [C_WIDTH - 1:0]，左操作数`。不代入父模块参数。单比特写所选风格的一位范围。保留已有注释。参数映射、位置连接、缺少定义或用途时不猜。

具名生成块及过程块的 `begin:标签` 写在同一行；块体另起一行并多缩进一级。函数与任务的关键字、类型和名称同属声明头，头部分号之后进入块体，结束关键字回到声明缩进。保留已有层次名、说明与调用时序。

- **版式**：检查 Tab 缩进、空格、空行、括号、`begin/end`、`always@(…)begin`、`end else begin`、case 和 packed range。进制整数字面量的位宽、进制和数字紧连，如 `32'h0000_0000`、`3'd2`、`1'b0`。保留符号标记、大小写、数字分组和 X/Z。短赋值优先单行。按缩进、空格、表达式及标点的显示宽度判断，超过 100 列才在支持的二元运算符前折行。不可拆的长标识符可超宽。清行尾空白，保留末尾换行。
- **模块与接口**：逐模块英中头紧贴对应声明上方，保留版权、依赖、修订和原 timescale；新文件用已确认的时间单位。缺头只生成字段骨架，功能、译文和历史由作者补实。按接口/通道分组，具名参数与端口映射逐行可读。`begin:gen_*` 标签、作用域、属性、公开端口/参数、位置绑定和求值顺序保持原义。
- **区域与注释**：非空区域标题以 46 个显示列居中，两端至少两根横线，奇数左多一根；长标题保留全文。首组说明紧接标题并贴近首个实体，后续组间空一行。前导注释与所属语句同缩进。信号尾注的 `//` 对齐所属标题右端的 `//`，按两者第一根斜杠的显示列核对。代码本身占到该列时，至少留一个空格再写尾注。
- **语义边界**：可将 `reg [7:0] a, b;` 分为两个同宽声明，保留驱动过程和声明初值。保全工具指令、include、块注释、宏续行和层次名；宏说明放在定义上方。注释或字符串中的反引号不算预处理指令。无法整体排版时，只合并分支外、与宏及注释无关的安全短赋值。纯排版保持名称。

预览退出 0 也可能有 diff。写回前对允许的位宽转换归一化，再检查语法树等价和二次排版稳定性。写回后再预览核对剩余差异；完整设计将最终源清单交[审查](../readable-verilog-review/SKILL.md)，单次排版交付 diff 即可。出现标题叠加、短头被覆盖、映射被压缩或块标签被拆开时保留原版；解析、等价性、稳定性或并发写入检查失败时报告原因。
