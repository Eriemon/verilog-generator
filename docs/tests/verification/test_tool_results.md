# 仿真回归

`test_self_check_markers_control_the_verdict` 让同一进程先输出成功，再输出带前缀或小写的失败词。即使进程返回零也必须判失败。对照含检查数的完整成功行，防止误伤已有 TB。

`test_nonzero_self_check_failure_is_not_an_environment_blocker` 以真实 vvp 打印带拍号的失败行并非零退出，检查 JSON 仍保留功能失败和诊断。切换为缺失实例后，编译失败须生成受阻文档。`test_self_check_markers_control_the_verdict` 同时验证成功行附带检查数、尚未完成的进度行及带冒号的错误行。

`test_marker_cannot_hide_malformed_four_state_trace` 用真实 Icarus 输出无引号的 x 和成功标记，要求第一次 verify 即失败并给出场景、拍号及端口。

`test_clocked_capture` 创建独立的时钟采样模块及自检 testbench，断言编译、运行状态和 CAPTURE_OK 输出。
`test_self_check_markers_control_the_verdict` 在临时目录运行三种零退出码的自检台。核对带计数的完成行通过、相似前缀不能充当完成行、同时出现成功与失败行时失败优先。

同一 TB 打印 TEST_FAIL 后用 $finish 正常退出，分别验证仅编译、无标记运行及显式标记三种模式的功能判定。

`test_cli_summary_preserves_the_full_simulation_transcript` 使用真实 Icarus 运行各含 753 行轨迹的通过和失配 TB。它核对进程退出码、回显长度、失败标记、轨迹计数及两个独立日志中的完整行数。

`test_compile_failure_appends_to_the_requested_markdown` 以故意无法编译的 Verilog 调用 verify，核对非零返回、用户已有回应被保留、原始文件名和待验证表进入指定 Markdown。

test_classification_and_block_skill_examples_run_together 直接从四个 SKILL.md 提取代码。测试台例化分组示例，编入生成位连接、函数和自动任务，检查数据、校验位及两个时钟沿之间的实数时间差。原文与格式化后的源码分别用 Icarus 的 Verilog-2001 模式运行。

自检示例回归直接提取 verify 技能的 Verilog，分别驱动已知正确值与未初始化输出。检查 PASS/FAIL 标记以及 vvp 的实际返回码，验证失败分支返回 1。
