# 工程目录管理

scripts/ 接受 BAT、CMD、PowerShell、Shell、Tcl 等工程脚本，也识别以 shebang 开头的无扩展名入口；docs/scripts/ 保持相同层次。其他工程代码目录误放的启动脚本会报告位置；供应商 IP 包可保留原有布局。spec/ 用于正式交付规格，docs/spec/ 用于可编辑规格与讨论稿。

workspace(root, initialize, extra) 按 rtl、sim、prj、ip、tools、scripts、spec、docs、model、tb、reports 核对路径；初始化可幂等补目录及受管源码的文档镜像。prj 只登记为工具工程目录，使用同样的文件占位和链接检查。其子树不进入 ALLOWED 的自维护源码扫描，避免把工具复制的源码或生成的 Tcl 重复列入手册。遇到文件占位或链接时报告，不迁移已有实现。按目录允许的扩展名遍历受管代码，排除虚拟环境、Python 缓存和 sim/build、sim/runs。逐个检查调度器传入的源清单角色。标准入口为 docs/spec/spec.json 和 model/model.py，与旧入口冲突时要求选定来源。返回清单可直接驱动逐文件文档覆盖检查。

source_issues 对外部指定或断点恢复的设计文件和 TB 共用同一套项目归属校验，返回所有问题，复用已扫描的文件清单。
