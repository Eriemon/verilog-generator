# 编译仿真

`trace_values` 逐行解析 `RVG_TRACE` 后的 JSON（兼容原有标量轨迹）。格式错误返回 stdout 行、列及可定位的 case、cycle 和 port。`verify` 在首次运行中校验所有轨迹行，自检标记无法覆盖解析错误。`trace_rows` 统计已解析行；工作流可传 `observed_trace` 接收同一批已解析值，独立执行时不另存大数组。

`verify` 在当前 Python 虚拟环境的 tools/iverilog 查找编译器、ivl 后端和 vvp。使用显式顶层、include 目录和 2001 模式编译到临时文件，成功后按请求运行 vvp。返回进程状态与真实 stdout/stderr，testbench 的功能性通过取决于其自检条件。

直接运行本技能的 simulate.py 即使用公共 verify 参数，驱动私有环境内的 Icarus。

`failure_line` 扫描 vvp 标准输出及错误流。显式标记按原拼写匹配，FAIL、以 `_FAIL` 结尾的词、ERROR 和 FATAL 忽略大小写。行尾、空白或冒号为边界。失败优先于成功，报告中保留实际失败行。独立 `verify` 可接受成功标记后的计数字段，如 `DONE checks=1`。完整设计和显式配置标记的兼容验证传入 `exact_pass=True`，要求整行匹配。

`probe_sources` 使用与工程相同的源顺序、include 目录和测试顶层展开 pyslang 实例。跳过未启用的 generate 分支，记录每个候选 DUT 的参数及层次名。在传入的 TB 文件内按源码字节位置识别打印 RVG_TRACE 的常量格式串。由后向前扩展该格式串和实参，先输出同一调用内实际端口的二进制值，再输出原有 JSON。仅临时目录下的副本参与本轮编译，用户源文件保持原样。未执行的分支不会产生采样。缺少可定位的打印点时，保留实际编译诊断，并由完整流程拒绝无法核对的轨迹。

未提供标记的独立调用只检查进程及轨迹格式。兼容流程传入 `observed_trace` 收集向量，即使没有约定成功行也会拦下明确失败行。单次扫描的 `self_check` 和 `functional_verdict` 供 CLI 及受阻报告共用。

环境中找不到 iverilog 或 vvp 时，诊断分别给出已安装总技能和开发仓库的环境脚本位置。

functional_verdict 表示功能自检；仅编译、无标记或未运行仿真返回 not_checked。显式失败标记或正常结束但未满足约定的标记判据返回 fail；模拟器正常退出且满足自检判据返回 pass。passed 和退出码兼容原有调用。

Windows 工具目录含空格时，`verify` 只在编译子进程中切换到 ivl 后端目录并传 `-B .`。源清单与 include 路径先绝对化，并补入原工作目录的 include 路径。vvp 仍从原工程目录启动，TB 相对向量路径继续有效。
