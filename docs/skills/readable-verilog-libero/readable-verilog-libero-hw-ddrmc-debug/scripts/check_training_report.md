# check_training_report.py

Microchip Libero SoC · PolarFire SoC DDR 与 fabric DDR 训练分析。check 核对控制器、构建及内存身份，按 scope/stage 唯一键检查计划覆盖和训练失败；拒绝把不同训练尝试拼在一起。时钟/复位未确认返回 incomplete。

在技能目录下按 examples/workflows.md 的参数运行。程序使用 Python 标准库读取提交的数据，只输出核查结果，不打开工具会话、修改工程或写设备。
