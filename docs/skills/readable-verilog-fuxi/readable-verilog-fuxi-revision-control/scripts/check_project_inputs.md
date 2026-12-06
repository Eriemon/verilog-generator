# check_project_inputs.py

inspect 解析已有 .hpr 的 AgateProject 根，提取 device、topModule 及按原顺序列出的 files/file。路径以工程文件的父目录为基准，识别 PRJ_DIR；未识别的变量、缺失字段或文件返回失败。检查只读，不能证明工程能被 Fuxi 编译。命令行输出 JSON，并通过退出码区分完整清单与缺件。
