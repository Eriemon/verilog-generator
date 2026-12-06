# check_simulation_marker.py

脚本保留首条以模拟器 Error: 或 Fatal: 开头的原始消息及行号（包括 ModelSim 的 ** 前缀），并优先判为失败。出现目标标记后仍发生致命错误时，不能用先前打印的 PASS 验收。

verdict 可去掉 ModelSim transcript 行前的提示符，只识别指定标签所在行开头的 PASS/FAIL。进程失败或出现同标签 FAIL 均优先判失败；零退出仍须恰有一次该标签的 PASS。多个 PASS 提示可能拼接了多次运行，其他标签的通过记录不会影响结果。输入应为单次仿真的原始日志，并传入真实退出码。
