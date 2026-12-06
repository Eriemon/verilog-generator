# run_placeroute.tcl

LIBERO_PROJECT 指向已有 .prjx 副本。默认运行 PLACEROUTE；指定 LIBERO_REBUILD_STAGE 时可选择 SYNTHESIZE、PLACEROUTE 或 VERIFYTIMING。打开工程前检查阶段，完成后用 get_tool_state 读回同一阶段并保存副本。只能用本轮报告与产物作出验收结论。
