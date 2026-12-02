# 排版回归

区域回归核对中文/混排标题的 46 列与奇偶余量、标题在组说明之前、CRLF、尾注释、源码位置、传统端口的直接输出驱动、块注释示例以及二次修正稳定。公开示例中同属标志区域的 reg 和 wire 保持同组。

`test_each_module_has_its_own_bilingual_header` 核对同文件两个模块各自的英文、中文名称及二次稳定性。`test_region_precedes_its_group_and_preserves_later_header` 验证组说明不会被自动标题隔断，后续模块已有的修订行仍在原位置。`test_group_spacing_and_trailing_anchor` 核对分组空行，以及声明尾注释与中文区域标题的显示列对齐。

`test_published_layout_keeps_header_and_region_ownership` 以公开示例检查文件头前导区原样保留、module 括号独立行、packed range 与端口名的间距、时序过程紧凑写法和区域标题的一致性，同时验证二次输出稳定。

独立编写的多目标采样模块验证声明分行、敏感过程数量、无初值保留、位置端口顺序和二次排版稳定。另一用例检查条件编译分支保留。

覆盖中、英、自定义三种区域标题，检查双语头、正文原文、二次排版稳定性和缺译名诊断。
