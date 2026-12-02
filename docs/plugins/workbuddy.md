# WorkBuddy 技能与插件

**开放平台「发布技能 → 上传代码包」**：直接选择 `workbuddy-readable-verilog-3.1.0.zip`。ZIP 根是一个带中英文展示名、描述、版本和作者的 SKILL.md；scripts、references、templates 内均只有文件。构建器以 3,000,000 字节为上限。根入口直接展示规范调度器的 0 号入口和 1–8 阶段、协作分工与完成条件；平台专用内容是发布字段与准备命令。首次调用由 scripts/prepare_suite.py 在独立缓存准备完整套件；运行时和资料均来自包内明文文件。平台审核由上传页面完成。[开放平台技能规范](https://open.workbuddy.cn/docs/skill)

**直接安装到桌面版**：在套件根运行 `.\install.bat -Platform workbuddy`、`.\install.ps1 -Platform workbuddy` 或 `bash install.sh --platform workbuddy`。默认安装到用户的 `~/.workbuddy/skills/`。在交互菜单选择 workbuddy 也可安装。WorkBuddy Code CLI 使用独立的 `~/.codebuddy/skills/`；需要该位置时用 `-PlatformRoot` 或 `--platform-root` 指向 `.codebuddy`。各平台独立，两个入口可任选一种，避免重复发现同名技能。

**客户端市场插件**：将 `workbuddy-marketplace-3.1.0.zip` 解压，在支持本地市场的 WorkBuddy/Code 插件管理器中添加含 `.codebuddy-plugin/marketplace.json` 的解压根目录。支持 CLI 的环境可运行：

```sh
codebuddy plugin marketplace add ./workbuddy-marketplace
codebuddy plugin install readable-verilog@readable-verilog-tools
codebuddy plugin list
```

将示例路径替换为解压目录。桌面版可在「插件 → 添加插件市场」添加已托管的仓库地址，再选择 readable-verilog 安装；远端须包含本版市场清单。安装后按客户端提示重新加载或开启新会话。技能可通过宿主展示的技能名选择，总入口为 readable-verilog-generator。

市场 source 为 ./skills，其内部的 .codebuddy-plugin/plugin.json 以 ./ 发现同级的 13 个技能。可执行脚本、参考资料随插件进入缓存。WorkBuddy 的两个轻量 ZIP 均不带离线 wheel。离线配置请向总技能的 scripts/setup_environment.py 传完整独立套件 wheelhouse 的 --wheelhouse 参数。选用受支持的 Python 解释器配置环境；升级后重查运行时绑定。若缓存不适合写入，用 READABLE_VERILOG_ENV 指向可写的专用环境，再执行该脚本。

[WorkBuddy 桌面插件](https://www.codebuddy.cn/docs/workbuddy/Plugins) · [市场格式及安装命令](https://www.codebuddy.cn/docs/cli/plugin-marketplaces) · [WorkBuddy Code 的技能目录](https://www.codebuddy.cn/docs/cli/skills)
