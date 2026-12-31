# 本地修订记录与调度回执

对应 skills/readable-verilog-schematic/scripts/schematic/revisions.py。history_file 根据工作区类型选定工作流目录下的 schematic/revisions/changes.jsonl，拒绝链接。history 读取有序行，_store 以同目录临时文件原子替换。待审阅集合直接取自该文件，避免双份队列状态不同步。change 生成一行上下文的 unified diff、实例和模块、前后版本、UTC 时间及网页作者标记 User。

locked 与总调度使用同一 .dispatch-lock。recording 先持久化 pending 再发布源码。发布抛错时还原记录。进程中断可能留下已登记但未落盘的差异，下次 review 会对照文件摘要报告冲突。这不是跨文件系统事务。外部编辑器未使用此锁，仍需要写前版本核对。

review 在锁内按每个文件最后一次修订的 after 摘要核对实际版本，列出保存后再次改动的文件。返回所有待处理项及受限差异，每条最多 2600 个字符，每批差异最多 6000 个字符，截断时由 history 路径和编号定位原文。令牌同时绑定全部待处理记录和磁盘版本。显式提交匹配令牌后状态为 reviewed，不会在下一次重复发送。verified 在设计调度通过且记录的审阅版文件匹配 verified_sources 时更新为 verified。独立仿真不会自动推进这个状态。
recording 支持一次登记多份源码的修订。review 把 pending 和 reviewing 纳入同一批次。开始审阅不改变令牌，_opinions 验证每条编号、结论和理由，再保存意见。question、issue 和附带疑问的意见进入 waiting。respond 在同一把锁内核对会话轮数，保存 accept、keep 或 reply，并重置为 pending。回复不自动执行建议代码。复位和整页源码变更触发重新核对契约。
