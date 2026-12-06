# check_radiant_source.py

source_set 只读取指定 Implementation 的直接 Source 记录。命令按 RDF 中的精确路径名称查找，再从 RDF 所在目录检查文件，分别返回声明与文件存在性。跨实现同名文件不会被合并；此检查不证明策略、条件宏或生成 IP 的间接输入正确。
