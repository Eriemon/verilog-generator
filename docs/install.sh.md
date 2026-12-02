# Shell 安装入口

在 Bash 中将 installer.manifest.env 按键值读取，检查重复键、选取可用 Python，从包根执行指定后端模块；路径和参数按数组传递。dry-run 和安装使用同一个套件事务入口。

按候选顺序实际运行 Python 版本探针，需要 Python 3.10 或以上。Git Bash 遇到不可运行的 WindowsApps 执行别名时继续寻找下一个解释器。
