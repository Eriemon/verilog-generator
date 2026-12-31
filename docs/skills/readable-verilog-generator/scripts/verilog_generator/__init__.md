# 包初始化

接口目录接口 interfaces.catalog 从 bus 专项脚本目录加载，按协议选择本地参考。

workspaces.layout 与 manuals.delivery 分别从 workspace 和 manual 专项的 scripts 加载，避免总技能重复持有目录定义或文档转换逻辑。

`debugging.locate` 从 readable-verilog-debug 子技能的 scripts 目录加载，共用原套件环境中的 pyslang。

共享包导入不加载编译器、仿真或解析器。各命令选择任务后加载实际实现。

当包来自总技能脚本目录时，按同级技能的绝对位置扩展包的模块搜索路径。devices.catalog 从 FPGA 子技能加载；规格、模型、RTL 实现、注释校验、排版、审查与仿真也从所属技能加载。普通 Python wheel 按标准包目录导入。

技能安装布局由模块所在位置及所属 SKILL.md 确定，用户指定的总技能目录可任意命名。Python wheel 使用其自身包布局。

源目录模式将同级 readable-verilog-precision/scripts 加入搜索路径。只有调度进入已授权的 run 动作后才导入 precision.search。普通 Python 构建通过 pyproject.toml 的 packages 与 package-dir 将 verilog_generator.precision 指向同一源码。

本地源码和并列安装时，将 readable-verilog-schematic/scripts 加入 verilog_generator 的包查找路径。只有执行 schematic 子命令才加载原理图解析与 HTTP 服务。
