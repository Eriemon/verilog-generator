# check_debug_binding.py

京微齐力 Fuxi · Fuxi Debug Insert 在 AMV 网表自动添加调试核。inspect 检查有序位图、时钟、深度、顶层和核身份，再核对 DXC 启用且没有手动 Debugware 并存。不会生成或下载码流。

在技能目录下按 examples/workflows.md 的参数运行。程序使用 Python 标准库读取提交的数据，只输出核查结果，不打开工具会话、修改工程或写设备。
