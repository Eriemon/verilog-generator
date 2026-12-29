# 排版回归

`test_port_regions_follow_interfaces_without_changing_positional_order` 使用含时钟复位、基态输入、幅值装载、状态和 AXI-Stream 握手的 QFT 接口，检查已有功能标题、自动补出的分组、相反方向的握手信号和二次排版稳定性。语言测试也覆盖端口区译名。

`test_separates_processes_and_retains_functional_groups` 用逆字母顺序的声明和连续赋值分组，检验原有空行及先后关系，并在两个相邻过程（后者无注释）之间检查空行和二次排版幂等。

UART 波特率发生器的实例回归核对具名参数与端口的完整换行、原顺序、分组对齐和二次稳定。generate 内的多实例用例核对注释、拼接、函数实参中的逗号、空连接与位置绑定。

`test_compact_task_calls_in_conditions_and_loops` 检查 if/else 链、case 项及三种循环体直接调用 task 的格式。带两条调用的 default 保留块，输出再次排版保持一致。

`test_compact_single_assignment_keeps_outer_else_binding` 复现空闲状态下的嵌套使能。检查紧凑单赋值、两个一元运算符、外层 else 的块边界及二次排版。

`test_based_literals_keep_their_spelling` 在 case、拼接和参数声明中混用紧凑与分散的字面量，检查定宽和无位宽形式、符号进制、四态数字与下划线。断言保留字符串和注释内的原文，并将结果再次排版验证幂等性。

区域回归核对中文/混排标题的 46 列与奇偶余量、标题在组说明之前、CRLF、尾注释、源码位置、传统端口的直接输出驱动、块注释示例以及二次修正稳定。公开示例中同属标志区域的 reg 和 wire 保持同组。

`test_each_module_has_its_own_bilingual_header` 核对同文件两个模块各自的英文、中文名称及二次稳定性。`test_region_precedes_its_group_and_preserves_later_header` 验证组说明不会被自动标题隔断，后续模块已有的修订行仍在原位置。`test_group_spacing_and_trailing_anchor` 核对分组空行，以及声明尾注释与中文区域标题的显示列对齐。

`test_published_layout_keeps_header_and_region_ownership` 以公开示例检查文件头前导区原样保留、module 括号独立行、packed range 与端口名的间距、时序过程紧凑写法和区域标题的一致性，同时验证二次输出稳定。

独立编写的多目标采样模块验证声明分行、敏感过程数量、无初值保留、位置端口顺序和二次排版稳定。另一用例检查条件编译分支保留。

覆盖中、英、自定义三种区域标题，检查双语头、正文原文、二次排版稳定性和缺译名诊断。

公开示例回归检查 packed range 后的端口分隔空格，配合独立字面量、具名绑定及幂等性检查。

嵌套作用域回归从 begin 换行后才出现标签的输入开始，检查 begin:标签、内层首条赋值、切片、子程序原型以及 integer/real 声明的缩进。内层同名网线与外层输出分别归组，并核验二次格式化和区域检查。

Markdown 示例的全库扫描与删注释反例见[示例回归](test_markdown_examples.md)。嵌套回归用两个相邻函数及不同宽度的中英混合标题，验证内层标题只影响本层，退出后恢复外层对齐列，二次渲染保持稳定。

`test_parenthesized_binary_operands` 将同一括号内的条件表达式接到各类算术、移位、比较、逻辑与按位二元运算符后，检查首次输出恰有一个空格且第二次格式化稳定。再以一元正负、逻辑非、归约、函数调用与时钟过程中的非阻塞赋值检查同形运算符的边界。
