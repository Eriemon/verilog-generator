# IDF 参数读回与 IP 生成

读取 XML 的实例头和参数列表，保留厂商实际字段及字符串值。逐项比较 `--expect KEY=VALUE`，扫描包装源码前剔除注释，核对声明的模块名。

生成模式以 IDF 所在目录为工作目录调用原生生成器。要求新包装文件和日志，检查退出码、错误和结束标记，随后重新读取可能已被生成器改写的 IDF。只读列举为 `inspected`，字段匹配为 `matched`，带生成证据为 `generated`。

参数、使用示例与交付条件见[对应技能](../../../../../skills/readable-verilog-pds/readable-verilog-pds-ip-configurator/SKILL.md)。

找不到生成器时报告具体程序；生成失败时从原生日志和本轮控制台提取第一条错误，保留错误原文、退出码及日志路径。
