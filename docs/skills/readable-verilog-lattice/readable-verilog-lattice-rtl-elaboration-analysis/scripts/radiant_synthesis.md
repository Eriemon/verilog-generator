# radiant_synthesis.tcl

从环境变量读取工程文件及 implementation 名称。检查 .rdf 扩展名与文件存在性后，使用 radiantc 的 prj_open 打开副本，以 prj_run 执行 Synthesis，再关闭工程。日志中的实现名和本轮阶段结果仍须读回核对。
