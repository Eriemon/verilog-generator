# 解析

`options` 选择 IEEE 1364 语法选项。`parse_text` 解析候选源码并报告行号，`source_tokens` 获取真实词法单元。`parse_files` 将工程文件和 include 目录绑定在同一个 SourceManager，使展开和诊断共享源位置。

parse_files 默认使用原有 Verilog 方言。带 SystemVerilog wrapper 的端口查询传入 systemverilog=True，由 pyslang 使用原生 SystemVerilog 设置；include 目录和源码管理器仍由同一路径管理。
