# FPGA 器件资源查询

资源字典负责将 CLI 名称与别名映射到类别，系列 README 的资源行决定这个系列可查询哪些手册。例如 `收发器` 命中 `transceiver`，`串并转换` 命中 `serdes`。`BRAM` 返回片上块 RAM，`lutram` 返回分布式读写存储器，iCE40 UltraPlus 另外有 `spram`。查询已识别但在该系列未收录的类别会返回 `resource_not_catalogued` 和该系列可选项。XPM、CDC、I/O 可以引用其他主目录中的实例，返回路径直接指向同系列的原文。

`lookup` 从 references/catalog.json 读取厂商、系列目录、别名和料号前缀规则。名称匹配忽略大小写、空白、下划线与连字符，保留 UltraScale+ 的加号。按厂商、系列和料号的交集匹配；宽泛架构对应多个系列时返回候选，补充 part 可继续缩小范围。

命中后 reference 指向 references/<厂商>/<系列>/README.md。指定资源后从该页取出相应子目录中的 Markdown，guides 返回文件绝对路径、所属厂商与正文。ram 与 BRAM 查询都访问 bram 子目录。正文包含适用配置、formal 或 wrapper 端口、接线、时序和预期。缺少公开端口声明时保留标注清楚的推断或包装实现。调度使用 detail=False，只交接引用。子技能和独立 wheel 均离线读取资料。
