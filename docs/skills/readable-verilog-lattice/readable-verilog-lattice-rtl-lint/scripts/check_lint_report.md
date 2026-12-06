# check_lint_report.py

Lattice · Radiant LSE RTL DRC 与 Diamond 设计规则审查。inspect 对完成标志、规则集、源覆盖与逐条发现进行核对。未处理的 warning/error 返回非零；豁免绑定具体规则和源码行并要求责任人及理由。只评审转录记录，不运行 LSE。

在技能目录下按 examples/workflows.md 的参数运行。程序使用 Python 标准库读取提交的数据，只输出核查结果，不打开工具会话、修改工程或写设备。
