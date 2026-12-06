# 原生格式示例回归

`test_scope_and_example_links_stay_with_the_individual_skill` 逐个检查八组主入口及演练页中的相对链接。主入口先给工程操作，再分流到本地演练；标题和发现描述不得重新绑定到本批测试用的板卡或实例。

入口 SKILL.md 负责通用工作流程。本测试先验证入口链接到自身的 examples/workflows.md，再从该演练页提取实际调用，以免固定正反例命令反过来决定技能入口的功能范围。

`test_documented_positive_and_negative_controls` 将目标技能逐一复制到不同临时目录。从入口指向的演练页读取调用本地检查器的整组示例命令，验证第一条成功、后续故障输入非零退出，且相应的 JSON 字段出现可解释的变化。包含 CWC 单元和 Efinity 向导核的原生字段对照。示例文件是教学字段片段，不作为原生 EDA 的运行记录。

`test_late_simulator_fatal_overrides_test_marker` 输入一个先打印目标用例 PASS、随后出现模拟器 Fatal 的单次日志；即便退出码为零也必须失败，并返回首条错误的行号。
