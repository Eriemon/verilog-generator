# 已有工程分流回归

`test_existing_project_and_resume` 解析实际 CLI 的简要回执，检查 debug 和 optimize 的每个步骤均在条件协作表中提供 FPGA 子技能入口。用例使用普通 RTL，确保未指定厂商时也能正常交接及续跑。

任务识别用例覆盖中英文流水化请求；真实 CLI 的优化路线还检查 review、edit、verify 三个阶段均能找到流水化技能。

`test_intent_and_explicit_selection` 对照中文故障、优化和新写含 debug 端口的模块，核对显式类型优先。

`test_existing_project_and_resume` 在只有 hdl/top.v 的临时项目中调用真实的简报 CLI。验证源码选择、现状规格中的端口/事件/写入目标、续跑对旧版的绑定，以及从故障定位切换到优化后得到独立步骤。核对编辑步骤与基线检查各自的 workspace 装载条件。检查全过程保留原目录与源码位置。

`test_included_header_remains_bound_to_original_baseline` 只修改预处理头文件，检查续跑仍引用初始规格并指出变更路径。

`test_syntax_error_is_debug_evidence` 输入有语法错误的 RTL，要求故障入口保留解析报告，即使无法展开 DUT 也能进入定位。
