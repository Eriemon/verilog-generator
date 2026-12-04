# 验证受阻回应

`record_simulation_blocker` 为 verify、run-workflow 和 dispatch 复用同一判定。最后一个进程非零或轨迹无法解析时附上实际命令、诊断和报告路径。有有效轨迹的数值差异沿用失配报告。独立安装器可直接加载同一记录函数，即使 Python 依赖尚未装好也能输出阻塞回应。

`write_blocked` 从工具参数和真实异常生成 Markdown。它在用户指定文件末尾记录本次验证状态、执行命令、stderr 和待验证表，保留用户已有的分析与差异。返回绝对路径供 CLI 摘要引用；此记录不改变工具退出码或验证结论。
