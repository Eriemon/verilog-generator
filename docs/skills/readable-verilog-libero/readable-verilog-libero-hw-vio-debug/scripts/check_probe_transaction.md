# check_probe_transaction.py

读回位宽与反馈字段均以 JSON 整数表示，缺值或布尔替代值会触发输入错误。写端显示值和独立反馈探针分别比较。

Microchip Libero SoC · SmartDebug Active Probe 的寄存器读回与单次写入。check 先验证身份、宽度及请求是否真有转换，再区分设置读回、独立设计响应和恢复。两份 JSON 必须来自同一个已获准的测试；不会通过脚本写设备。

在技能目录下按 examples/workflows.md 的参数运行。程序使用 Python 标准库读取提交的数据，只输出核查结果，不打开工具会话、修改工程或写设备。
