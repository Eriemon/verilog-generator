# check_capture_window.py

Microchip Libero SoC · Libero Identify 片上逻辑分析采集。check 校验唯一列名、连续样本号、所需前后窗口以及触发样本的值。边沿模式还检查前一拍反相值。无法解析或不足以覆盖请求时返回非零并给出原因。

在技能目录下按 examples/workflows.md 的参数运行。程序使用 Python 标准库读取提交的数据，只输出核查结果，不打开工具会话、修改工程或写设备。
