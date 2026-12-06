# check_link_trace.py

Microchip Libero SoC · PolarFire PCIe 在 SmartDebug 中的训练与链路核查。check 按递增时间读取译码状态、link-up、GT/s 与宽度，保留首次达到目标的时间、后续回退和末尾连续达标次数。只判断所提供的窗口，间歇采样不能证明两个样本之间始终无错误。

在技能目录下按 examples/workflows.md 的参数运行。程序使用 Python 标准库读取提交的数据，只输出核查结果，不打开工具会话、修改工程或写设备。
