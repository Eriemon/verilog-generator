# 整页编辑和复位事务

对应 skills/readable-verilog-schematic/scripts/schematic/workspace_edit.py。source_bytes 从原始文件恢复 UTF-8 BOM 和换行方式，拒绝空字符、预处理及系统任务变更。只允许由当前编译清单列出的源文件。浏览器不可通过包含文件、绝对路径或相对跳转选择任意文件。

update 使用 fresh 获取最新快照及语法树，针对源码或复位生成候选集合。所有候选在同一个临时工作区严格展开。复位编辑还要检查原有层次和端口不变。预览对每份文件返回更新内容、实例路径和紧凑差异。复位保存要求令牌与原快照及所有候选内容一致，再交 publish_batch 统一发布和记录。错误回传源码行列供前端定位。