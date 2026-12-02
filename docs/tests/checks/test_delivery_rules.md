# 审查回归

`test_structural_errors` 分别创建不同过程驱动同一变量、连续赋值环路和悬空输出，核对诊断规则及失败状态。

`test_source_location_and_architecture_selection` 对比四个异或运算在默认与专项检查下的结果，另以过程驱动 wire 检查真实错误位置。
