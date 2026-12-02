# 完整流程回归

`test_compare_actual_trace` 使用独立编写的选择器、testbench 和两元素参考数组，验证规格文档、真实仿真和逐值比较。换入一条错误期望确认验收失败。
功能示例回归渲染随包寄存器规格，检查三组示例的读图说明、居中表格及错误输出值与独立模型锚点的分歧。

`test_unlinked_case_shows_sparse_expectations_at_labelled_cycles` 用持续 40 拍的输入和第 40 拍的独立预期覆盖未绑定时序图的旧模型场景，核对折叠后的真实拍号、波形文件和说明。绑定图的测试同时检查正文省略逐拍表及 WaveJSON 围栏。
