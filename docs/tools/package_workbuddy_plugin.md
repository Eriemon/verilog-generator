# WorkBuddy 打包

本工具用于 v3.3.x 历史版本，v3.4.0 已退出 WorkBuddy 发布流程。

`build` 将两份市场清单仅写入本地市场 ZIP。工作树内如有自定义清单，则读取并核对配对关系和版本；从干净源码构建时用当前版本生成默认清单。默认套件、源码回执及 Git 跟踪均排除这些目录。

运行 `python tools/package_workbuddy_plugin.py`，默认输出到 dist/，可用 --out-dir 指定位置。build 复用标准套件打包清单与正式技能内容，生成两种 ZIP。

- 开放平台单技能包：根 SKILL.md 使用发布专用双语元数据并填入 VERSION。scripts、references、templates 中存放明文文件，每个路径最多两段；templates/suite-files.json 映射原文件及摘要。拒绝扁平文件名冲突，保留各项技能职责、依赖清单、脚本与参考资料。
- 客户端市场包：包含市场与插件清单和规范技能树，可安装到 WorkBuddy 插件缓存。两包生成后检查每个 ZIP 实际大小不超过 3,000,000 字节，再替换输出文件。两个轻量包均用现有环境；离线依赖从标准发行包提供。

upload_entry 以套件源文件的标题和完整正文生成上传入口。在标题下面插入平台缓存准备说明，使用 WorkBuddy 专用 frontmatter；把正文中的本地链接转换为 ZIP 内实际存在的浅目录资源。规范目录中的原件仍逐字节随包还原。

所有 SKILL.md 的相对链接按入口的实际位置映射到浅目录；构建时验证逆向映射可还原原文。非入口参考资料保持原字节。

`build` 另生成 `workbuddy-offline-windows-x64-cp311.zip`，根目录含 Icarus 上游二进制、源码和构建材料，wheelhouse/ 含锁定的 CPython 3.11 依赖。它与商店和市场两个轻量 ZIP 分别写出。只上传商店包，配套 ZIP 通过本地部署交付。
