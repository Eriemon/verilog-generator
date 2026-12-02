# BAT 安装入口

终端中运行 `install.bat` 会显示平台菜单。用 `install.bat -Platform deepseek` 直接选择 DeepSeek。平台选择失败时 BAT 透传后端的非零退出码。

读取 installer.manifest.env 中的 PowerShell 候选与失败退出码。选定宿主后调用同级 install.ps1，传递原始参数并将其退出码返回给 cmd。未发现可用宿主时按启动配置报错。
