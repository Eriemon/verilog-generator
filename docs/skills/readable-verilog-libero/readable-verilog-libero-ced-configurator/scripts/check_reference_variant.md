# check_reference_variant.py

Microchip Libero SoC · PolarFire SoC 参考设计的变体配置与生成。inspect 在给定工程根内逐项定位计划列出的 UTF-8 文本文件，按精确子串检查目标配置和 SHA-256。仅说明文件含指定内容，不解释项目 XML/Tcl 语义，也不证明下游阶段成功。

在技能目录下按 examples/workflows.md 的参数运行。程序使用 Python 标准库读取提交的数据，只输出核查结果，不打开工具会话、修改工程或写设备。
