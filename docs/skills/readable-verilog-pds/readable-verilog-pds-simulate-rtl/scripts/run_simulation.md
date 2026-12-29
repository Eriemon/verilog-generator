# RTL 自检入口

`simulate` 将 FAIL、带前缀的 `_FAIL`、ERROR 和 FATAL 作为行首失败词，忽略大小写并检查后续是否为冒号、空白或行尾。任一阶段出现失败词就保留原始输出并返回失败，即使其他行包含完成标记。

`simulate` 使用独立临时映像，按传入顺序加入头文件目录、模型搜索目录和源文件。先运行 Icarus 编译，再调用 vvp；保留调用目录以支持测试台相对数据路径。

每阶段分别检查退出码、错误标记和超时。运行阶段必须打印与 `--pass-line` 完全相同的一行。失败时 JSON 返回失败阶段和工具输出，无完成标记单列为 `no_completion_marker`。

参数、使用示例与交付条件见[对应技能](../../../../../skills/readable-verilog-pds/readable-verilog-pds-simulate-rtl/SKILL.md)。

缺少工具时分别指出编译或仿真阶段与工具名。通过标记未出现时，保留预期整行和实际仿真输出。
