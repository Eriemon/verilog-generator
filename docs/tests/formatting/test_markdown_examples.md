# Markdown 中的 Verilog 示例

`examples` 按 Markdown 围栏分隔代码，识别 Verilog 标记及可识别的未标记 RTL。扫描根目录 README、技能正文、FPGA 与总线参考页，以及维护的文档、资产和工具目录；构建包和历史交付目录不作为源码重复扫描。

`issues` 对完整模块调用现有模块头、区域、信号和过程检查。纯端口表只补解析所需的 endmodule，模块体或过程片段临时放入相应上下文；诊断映射回 Markdown 原行号。端口方向前缀只检查模块自身的声明；具名原语 formal 由器件手册与例化回归核对。没有用途尾注与已有尾注错列分别检查，也检查参数命名及一行声明多个变量。

`test_published_examples` 逐一检查文档代码。`test_missing_comments_in_reference_and_misnamed_port_are_detected` 在内存中删除参考页的模块头字段、区域、端口和声明尾注、声明组说明、assign 与 always 用途，或改坏尾注对齐和包装端口名，逐项断言相应诊断。`test_readme_excerpts_match_the_linked_rtl` 将中英文展示代码的 token 与真实计量器源码的连续片段对照，允许翻译注释。
