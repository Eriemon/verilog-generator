# 时钟对与分析角检查

`check` 识别 RTR 时钟表、setup/hold 表格的开始与结束，按指定时钟查周期，并仅提取该时钟自发自收的数值行。逐分析角保存最差裕量、总裕量、失败和总端点数。

任一负裕量或失败端点返回 `violation`。报告无完成尾标、周期不符或缺少有效端点返回 `insufficient`。`clock_pair_met` 仅适用于所查时钟对；格式不支持或报告损坏时不能签收整个设计。

参数、使用示例与交付条件见[对应技能](../../../../../skills/readable-verilog-pds/readable-verilog-pds-timing-methodology-checks/SKILL.md)。

周期不符时分别列出预期和实测纳秒数；缺失或重复的时钟项单独报告。

`worst_paths` 按每个详细路径的 Startpoint 分段，读取 Endpoint、Path Type、发射与捕获时钟以及 Slack。只保留两个时钟均命中请求的路径，按分析角和 setup/hold 分别取最小裕量；汇总表本身无法推导端点名称。
