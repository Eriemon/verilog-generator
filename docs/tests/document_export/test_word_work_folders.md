# Word 工作目录回归

`test_blocked_word_activation_times_out_before_writing_outputs` 在临时脚本副本中让 Word 激活一直等待，使用真实父子 PowerShell 进程核对 45 秒超时、原 DOC 保全及中间文件清理。

`test_invalid_process_temp_reports_path_before_export` 只修改测试子进程的 TEMP 和 TMP，让两者指向临时工程中的普通文件。通过真实 PowerShell 入口分别检查诊断和强制 Word 导出，核对非零退出码、错误路径、已存在的 DOC 内容和中间目录清理。正常 Word 导出使用单独的桌面集成测试。
