# 工作区与手册回归

`test_tool_projects_are_preserved_outside_the_source_inventory` 检查只读模式报告缺少 prj、初始化补建、重复初始化保留已有 Vivado/VCS/DC 工程，以及工具产物不进入自维护源码清单。若同名文件占位，初始化必须报告冲突并保存原内容。

`test_hung_automatic_export_retries_only_clean_inputs` 在发布器的进程边界模拟超时，留下部分 DOC 和临时 HTML。用例检查第二次转换选择 LibreOffice，新目录只有三个原始 Markdown，并在第二后端不可用时保留错误、保持发布目录为空。这个用例检验超时路由，实际 DOC 内容由桌面 Word 集成用例检查。

另验证启动脚本的归属、无扩展名入口和镜像文档名。正式规格测试覆盖三件套的位置、相对媒体、重复发布与人工修改保护，仅测试文件发布；二进制格式由实际 Office 导出验收。

验证初始化八个必需目录及文档镜像。两个不同层次的同名 RTL 分别对应各自的文档；错误归属仅报告，原件保留。Python 用例核对完整的类/方法名、四节说明、源码摘要及修改后的过期检测。
