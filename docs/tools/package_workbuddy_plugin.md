# WorkBuddy 打包

运行 `python tools/package_workbuddy_plugin.py`，默认输出到 dist/，可用 --out-dir 指定位置。build 复用标准套件打包清单与正式技能内容，生成两种 ZIP。

- 开放平台单技能包：根 SKILL.md 使用发布专用双语元数据并填入 VERSION。scripts、references、templates 中存放明文文件，每个路径最多两段；templates/suite-files.json 映射原文件及摘要。拒绝扁平文件名冲突，保留全部 13 个职责、依赖清单、脚本与参考资料。
- 客户端市场包：包含市场与插件清单和规范技能树，可安装到 WorkBuddy 插件缓存。两包生成后检查每个 ZIP 实际大小不超过 3,000,000 字节，再替换输出文件。两个轻量包均用现有环境；离线依赖从标准发行包提供。

upload_entry 以套件源文件的标题和完整正文生成上传入口。在标题下面插入平台缓存准备说明，使用 WorkBuddy 专用 frontmatter；把正文中的本地链接转换为 ZIP 内实际存在的浅目录资源。规范目录中的原件仍逐字节随包还原。

所有 SKILL.md 的相对链接按入口的实际位置映射到浅目录；构建时验证逆向映射可还原原文。非入口参考资料保持原字节。
