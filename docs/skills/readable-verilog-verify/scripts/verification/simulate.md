# 编译仿真

`trace_values` 逐行解析 `RVG_TRACE` 后的 JSON（兼容原有标量轨迹）。格式错误返回 stdout 行、列及可定位的 case、cycle 和 port。`verify` 在首次运行中校验所有轨迹行，自检标记无法覆盖解析错误。`trace_rows` 统计已解析行；工作流可传 `observed_trace` 接收同一批已解析值，独立执行时不另存大数组。

`verify` 在当前 Python 虚拟环境的 tools/iverilog 查找编译器、ivl 后端和 vvp。使用显式顶层、include 目录和 2001 模式编译到临时文件，成功后按请求运行 vvp。返回进程状态与真实 stdout/stderr，testbench 的功能性通过取决于其自检条件。

直接运行本技能的 simulate.py 即使用公共 verify 参数，驱动私有环境内的 Icarus。

提供一对标记时，`verify` 从 vvp 的 stdout 和 stderr 匹配独立输出行；行可只含标记，也可在标记后以空格附带检查数或错误信息。记录 `self_check.pass_seen` 和 `fail_seen`。进程返回 0、成功标记出现且失败标记缺席时通过。编译失败不会读取编译日志作为自检证据。只检查进程或比较独立参考轨迹的已有调用保持原行为。

环境中找不到 iverilog 或 vvp 时，诊断分别给出已安装总技能和开发仓库的环境脚本位置。

functional_verdict 表示功能自检；仅编译、无标记或未运行仿真返回 not_checked。显式失败标记或正常结束但未满足约定的标记判据返回 fail；模拟器正常退出且满足自检判据返回 pass。passed 和退出码兼容原有调用。

Windows 工具目录含空格时，`verify` 只在编译子进程中切换到 ivl 后端目录并传 `-B .`。源清单与 include 路径先绝对化，并补入原工作目录的 include 路径。vvp 仍从原工程目录启动，TB 相对向量路径继续有效。
