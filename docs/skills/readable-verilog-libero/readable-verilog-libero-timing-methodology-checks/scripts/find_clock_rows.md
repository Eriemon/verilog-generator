# find_clock_rows.py

clock_rows 逐条解析 CSV，在同一条记录中寻找相邻的时钟名和 Clock Constraint 字段，保留行号与全部原始字段。命令要求 max 与 min 是不同文件，并在两者均找到记录时返回零。文件种类、工作角、周期、slack 和未约束路径仍从原始报告核对，字段布局不同的报告应另按其表头分析。
