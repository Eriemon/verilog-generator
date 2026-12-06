# 从输入清单重放工程

`relative_path` 拒绝绝对路径、父目录跳转及空路径。`rebuild` 在复制前核对源文件及解析后的位置，创建新的运行目录，只复制明确列出的输入，按复制后的文件计算 SHA-256。

以新目录作为工作目录执行 Tcl，工具输出留在 `pds-replay.log`。只有退出码、指定动作完成行、无错误和新增非空产物四项均成立才返回 `rebuilt`。失败保留目录供检查；需要另外核查 Tcl 动态引用与原工程的设计等价性。

参数、使用示例与交付条件见[对应技能](../../../../../skills/readable-verilog-pds/readable-verilog-pds-revision-control/SKILL.md)。

缺少输入时返回具体相对路径；找不到 PDS 时给出所需程序和 --shell 参数，且不会先创建重放目录。
