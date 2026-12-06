# check_design_spec

`check(spec, sources)` 先核对单时钟规格的顶层、端口方向和位宽、时钟周期、周期行为、验收场景及待决项。无 RTL 时只需 Python 标准库。输入源码后，`formal_ports(top, sources)` 用 pyslang 解析整组文件并展开顶层，比较接口集合、方向和位宽。命令输出 `spec_ok`、是否执行了 RTL 对照及差异列表。板级接线、物理约束、读延迟行为与实际器件支持另行验证。
