# 静态审查

`review` 复用同一语法树做展开和 pyslang 数据流诊断。`architecture` 按请求分析赋值右侧的运算和读源，报告能确认的源级下界，并指出需要判定的 FSM。工具或证据不能证明的项目不作为已完成的外部验证。

直接运行本技能的 design.py 可传 RTL 文件、include 目录及显式架构检查；结构诊断来自本技能相邻的 structure.py。
