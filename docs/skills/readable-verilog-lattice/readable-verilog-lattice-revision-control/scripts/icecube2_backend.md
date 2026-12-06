# icecube2_backend.tcl

从含综合网表的干净工作副本调用。四个参数分别为器件与封装组合、顶层、EDIF 文件基名和原工程完整后端选项字符串。脚本检查 EDIF 和 SBT_DIR 下的厂商 Tcl 库再加载后端，将工作目录作为工程与输出目录。由 run_sbt_backend_auto 解释约束及后端参数。检查 router 报告和 bitmap 产物的实际生成情况以确认复现阶段。
