# Windows 离线与联网回归

本测试用于已启用 WorkBuddy 的历史套件。默认 Windows 技能包仍有独立安装测试。

`test_store_bootstrap_and_large_rtl_in_chinese_paths` 在含中文和空格的临时工程打包并还原真实商店入口，检查上架 ZIP 中没有二进制包和 wheels。从 PATH 移除 conda 与外部 Icarus，并用 CPython 3.11、--setup 和配套 ZIP 初始化私有环境；真实编译超过 100 KB 的单文件，vvp 必须报告 PASS。维护者设置 RVG_TEST_ONLINE_ICARUS=1 时，删除临时配套 ZIP，保留本地 Python wheels 以隔离变量，断言进入真实下载分支并复验同一 RTL。
