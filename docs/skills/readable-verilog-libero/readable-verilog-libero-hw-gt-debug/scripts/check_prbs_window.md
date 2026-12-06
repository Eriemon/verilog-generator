# check_prbs_window.py

两端记录的 `rate_gbps` 必须是相同的正数。若测试途中改变线速应另起观测窗，即使计数器仍然递增也不能合并。

Microchip Libero SoC · SmartDebug SmartBERT 误码与 Eye Monitor。evaluate 验证前后身份与计数，计算有效位和错误增量。零错误时用 1−0.05^(1/N) 得单侧二项上限；有错误时只比较观察值。失锁、重置、回卷或缺失数据返回非零。

在技能目录下按 examples/workflows.md 的参数运行。程序使用 Python 标准库读取提交的数据，只输出核查结果，不打开工具会话、修改工程或写设备。
