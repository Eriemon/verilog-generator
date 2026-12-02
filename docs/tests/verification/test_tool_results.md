# 仿真回归

`test_clocked_capture` 创建独立的时钟采样模块及自检 testbench，断言编译、运行状态和 CAPTURE_OK 输出。
`test_self_check_markers_control_the_verdict` 在临时目录运行三种零退出码的自检台。核对带计数的完成行通过、相似前缀不能充当完成行、同时出现成功与失败行时失败优先。

同一 TB 打印 TEST_FAIL 后用 $finish 正常退出，分别验证仅编译、无标记运行及显式标记三种模式的功能判定。
