# 静态审查

`review` 在同一展开结果上运行 `drivers` 和 `continuous_findings`，前者核对输出覆盖与重叠驱动，后者按实际实例的连续赋值检查反馈。两者都只对通过语法和展开诊断的设计执行。TB 的注释检查不引入硬件组合路径规则。

`review` 复用同一语法树做展开和 pyslang 数据流诊断。`architecture` 按请求分析赋值右侧的运算和读源，报告能确认的源级下界，并指出需要判定的 FSM。工具或证据不能证明的项目不作为已完成的外部验证。

直接运行本技能的 design.py 可传 RTL 文件、include 目录及显式架构检查；结构诊断来自本技能相邻的 structure.py。

review 在同一次 pyslang 展开中执行 procedural_findings，默认对硬件过程报告依赖链和循环乘法复制风险。显式 architecture_checks 仍追加扩展检查。报告的 procedural_paths_checked 标记本次是否完成硬件路径筛查，hardware=False 用于规格已指定的纯仿真设计。

review 对每个模块检验实际端口声明，并在硬件路径筛查完成后写入 continuous_drivers_checked，供缓存区分旧版只检查 always 的结果。

`review` 的 `structural_passed` 记录展开和结构结果，`comments_passed` 记录本批源文件的注释结果。展开失败时注释结果为 null。两项通过才返回 passed。独立命令默认验收显式传入的文件；dispatch 经 comment_files 指定自维护 RTL，其他源文件参与展开。

开启 fix_alignment 时，在显式可写的自维护源内合并已识别的字节编辑，只调整已有标题和尾注。写回发生后从磁盘重建语法树，返回最终报告及 aligned_files 的文件名和 SHA-256。检查模式只报告差异。

testbench_comments_only 复用同一解析器和注释规则，通过源清单、include 路径和自维护文件范围定位 TB；检查语法树上的声明与过程，略过硬件数据流分析。对齐修改后以同种模式重新读取源文件。
