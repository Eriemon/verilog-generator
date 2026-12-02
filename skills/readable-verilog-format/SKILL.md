---
name: readable-verilog-format
description: Use when previewing a formatting diff or applying the project's deterministic layout to a Verilog file, including post-generation and post-edit formatting.
---

# 脚本排版

处理模块接口时，先核对[版式与功能分区](../readable-verilog-generate/references/interface-standard.md)。总线和通道 banner、组说明、独立参数映射与端口映射行、`begin:gen_*` 标签都属于可读性验收。脚本退出 0 和第二次无差异只能证明输出稳定。候选把多条映射压到一行、增加同义标题、拆开块标签或覆盖短头时，保留原版并报告差异。

当前 `format_file` 按 UTF-8（可带 BOM）读文件。对含中文的现有工程先确认原编码；GBK/GB18030 原件仅在临时 UTF-8 副本中预览。禁止用忽略解码错误或替换字符的方式写回。

使用工程规格时，预览、写回和区域检查均传 `--spec <工程规格.json>`。正文由作者按 comment_language 撰写，脚本排版区域标题并保留模块双语头。以下示例中 $rtl 是源码路径，$spec 是规格路径。

```powershell
& $py -m verilog_generator format $rtl --spec $spec          # 预览；stdout 是 diff
& $py -m verilog_generator format $rtl --spec $spec --write  # 写回；检查退出状态
```

仅处理区域时，运行 `python -m verilog_generator format <文件> --spec <规格.json> --check-regions` 查原件行号、标题宽度与代码归属；将选项换成 `--regions-only` 预览注释 diff，加 `--write` 写回。区域标题以 46 个显示列为目标，两端各至少留两根横线；较长标题保留完整文字。剩余横线居中，奇数左多一根。修正后再检查；`region.owner`、`region.order` 要看对应实体与依赖，再决定改标题还是调整代码位置。

缩进、运算符空格、折行、空行、括号和 `begin/end` 换行、对齐、声明分行、区域 banner 与双语文件头由 formatter 处理。普通表达式超过约 100 列时在支持的运算符处折行；长标识符及其他无法安全拆开的内容可能超宽。头部元数据沿用源码事实。排序须保持接口绑定及求值顺序；已有公开端口、参数和位置连接保序。

逐个检查模块头，英段在前、中段在后，字段指向紧随其后的模块。手写头的版权、依赖表和修订行保持原样。区域 banner 放在该区第一组说明之前；首组紧接标题，组说明紧贴首个实体，后续组间留一空行。过程和 case 分支的前导说明与目标同缩进，尾注释在组内按显示列对齐，长语句允许右移。宏续行的说明放在宏定义上方，以免破坏反斜杠。

脚本只为缺头的模块生成已知名称和字段骨架。功能摘要、双语翻译、依赖版本和历史事件由生成或编辑技能依据事实填写。复核分支注释属于哪个 case item、实例用途说明是否紧贴实例，以及多行宏的最后一个有效字符是否仍是续行符。

检查文件头的模块名、时间单位、参考资料、依赖和修订记录与实际文件一致。新建文件采用项目确认的 timescale；已有仿真时间单位和精度保持原义。端口按接口和通道分组，输出声明、驱动连线与输出处理相互对应。用 Tab 表达层级，清除行尾空白，保留文件末尾换行。普通说明用贴近实体的单行注释，具名实例参数和端口映射逐项可读。已有块注释中的工具指令、宏续行、include 片段、属性和层次标签须保全。格式化不根据旧名字猜测功能或改名。

格式化已有 RTL 时，保留文件头及修订历史，并识别现有区域标题。检查 `always@(…)begin`、`end else begin`、`case(…)` 和 packed range 的位置。发现叠加标题或头部内容变化时，查看 diff 并定位 formatter，不用改 RTL 行为消除版式差异。

例如 `reg [7:0] a, b;` 可以排成两个同宽声明；驱动这两个信号的同一个 `always` 保持一个过程。无声明初值的寄存器保持无初值。宏展开或无法独立解析的条件段可能原样保留。

预览成功的退出码是 0，即使存在 diff。写回前脚本会重新解析候选并核对二次排版稳定性。用户需要确认最终版式时，再跑预览，核对预期改动和剩余差异。解析失败、语法不等价、并发修改或二次结果不稳定时，保留原文件并报告具体错误。
