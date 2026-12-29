# 审查回归

`test_elaborated_net_coverage_and_feedback` 对四位输出分别检查单个位段、互补切片、重叠驱动和高阻释放。互斥 generate 在两种选择下均只能保留一个方向的数据通路。将网线声明赋值和连续赋值接成实际闭环时必须报 `comb.feedback`。

`test_only_parameter_port_declarations_use_config_prefix` 比较模块头的两个参数、内部派生常量、状态码和传统端口声明之后的模块体参数，核对违规标识符与行号。常量表达式对 `C_N` 的引用保持合法。

`test_each_always_needs_its_own_attached_explanation` 对比相邻时序块中的独立说明、前块尾注、单独的区域标题和带属性的过程；核对两处缺说明的源码行号。

`test_real_and_cached_output_drivers` 同时展开嵌套重复实例、真实悬空输出、不同参数实例，核对精确的悬空层次集合。

`test_structural_errors` 分别创建不同过程驱动同一变量、连续赋值环路和悬空输出，核对诊断规则及失败状态。

`test_clocked_always_counts_distinct_written_registers` 对比时序拼接、组合拼接、分开的寄存器及同一变量的多次切片写入，并核对建议行号。`test_state_register_transition_and_output_are_independent` 先用比较表达式作为独立输出，再引入非阻塞次态赋值和非法态自保持，核对默认审查的诊断。

`test_source_location_and_architecture_selection` 对比四个异或运算在默认与专项检查下的结果，另以过程驱动 wire 检查真实错误位置。

生成循环、函数和任务的回归分别检查缺注释与已注释的源代码位置。连续赋值回归在相邻赋值、空行、区域标题与前条尾注之间切换，验证一条 // 可覆盖同组而不能跨组。

默认审查回归串接阻塞赋值和模块内函数以检查操作顺序、端点和行号。循环用例比较相同循环界下的逐项累积、独立连线和并行乘法，另核对单次循环、互斥分支、非阻塞寄存边界和纯仿真目标。

比较直接写在 D 端的算式、拆成 wire 初始化加显式 assign，以及中间插入组合块或真正寄存器的结果。

`test_review_cli_checks_actual_module_documentation` 直接调用默认 review 命令，断言裸源码和排版后的空头均返回 1，填写模块头、区域和用途后的版本返回 0。逐项改坏头字段、声明、赋值、过程或端口注释，检查诊断类型；同文件的第二个模块需有独立头。另验编译指令前的头部，以及参与展开的第三方文件的验收范围。module_header.txt 提供双语字段，测试为具体模块填入名称和用途。

注释对齐用例逐字节核对 UTF-8 BOM、CRLF、已有注释和 RTL 内容，比较自维护文件与只参与展开的源文件，并验证第二次执行无写回。

模块头回归在同一份已通过的源码上替换英中参考资料字段，经真实 review 命令核对退出状态和诊断。正常样例覆盖无引用、题名、多行内部文件和仓库地址，以及英文两种字段拼写。无效样例覆盖平台名、占位条目、缺仓库名的网址、仅项目名、第二条无效及英中数量不一致，均须产生 `header.references`。
