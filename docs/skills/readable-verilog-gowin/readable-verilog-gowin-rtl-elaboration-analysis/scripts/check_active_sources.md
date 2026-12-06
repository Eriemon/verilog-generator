# check_active_sources.py

inspect 按 GPRJ 的 FileList 顺序列出显式启用和停用的文件，并从工程所在目录检查启用条目是否存在。只接受样例所覆盖的 enable=0/1 表示；未识别的条目直接报告。--require 对比清单中的精确路径，文件存在和启用是两项不同检查。
