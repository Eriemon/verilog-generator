# PowerShell 安装入口

从脚本所在目录读取唯一的 installer.manifest.env。按该文件声明的解释器候选调用 `tools.install_suite` 并透传平台、源目录、目标目录、DryRun、Json、Replace 和 Yes 等参数。真实安装依据后端校验的回执和整套成员清单写入，返回后端退出状态。
