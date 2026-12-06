# check_system_connections.py

Microchip Libero SoC · Libero SmartDesign 多 IP 组装与系统验收。inspect 要求输出到输入、接收端唯一驱动、宽度及域一致，并检查所有列入计划的必需输入。按 master 将地址区间作为左闭右开区间排序，检测重叠或无效大小。

在技能目录下按 examples/workflows.md 的参数运行。程序使用 Python 标准库读取提交的数据，只输出核查结果，不打开工具会话、修改工程或写设备。
