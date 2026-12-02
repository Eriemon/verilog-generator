# 规格输出

`identifier` 约束模块、端口和图名，避免路径穿越。`load_spec` 读取单模块或 modules 数组，核对接口方向、重名和顺序。`write_specs` 从已确认字段写模块 Markdown、WaveJSON 与嵌入式 WaveDrom 图，缺少时序图或场景冲突时停止。此工具产出 WaveJSON，由支持 WaveDrom 的查看器渲染。

直接运行本技能的 specification.py 使用 write-spec 参数写出模块规格。
本路径保留旧脚本与 Python 导入入口；规格解析、文档与波形生成由 readable-verilog-spec 持有。
