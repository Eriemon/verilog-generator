# 独立技能版本

每个顶层技能和厂商专题都在自己的 `SKILL.md` 中记录 `metadata.version`。创建时为 `"v1.0.0"`。此后，每个修改该文件正文的 Git 提交累计一次。补丁号和次版本号均逢十进一，套件的 `VERSION` 独立维护。

| 创建后的正文修改提交数 | 技能版本 |
| ---: | --- |
| 0 | v1.0.0 |
| 1 | v1.0.1 |
| 9 | v1.0.9 |
| 10 | v1.1.0 |
| 99 | v1.9.9 |
| 100 | v2.0.0 |

## Git 计数

- `body_version` 查询当前入口和 `PRIOR_ENTRIES` 中的历史路径。总调度器追溯到仓库根的 `SKILL.md`，RTL 实现技能追溯到旧的 `readable-verilog-generate`。仅移动文件保留原有计数。
- `committed_files` 批量读取提交及父提交的入口文件。`markdown_body` 取开头 YAML 之后的正文，将 CRLF 统一为 LF。历史文件缺少 YAML 时，全文作为正文。仅改元数据、脚本、参考页或导航 README 均不计数。
- 同一提交修改一个技能的多处正文只计一次。提交对旧正文的恢复也计一次。合并沿用任一父提交的正文时不另计，合并产生区别于所有父提交的新正文时再计一次。
- 工作区内的草稿在提交后才计数。尚无历史的新技能使用初始版本。

## 同步和检查

在完整 Git 检出中，`sync_versions` 固定本次计算的 HEAD，再逐个检查技能。浅克隆会提示历史不完整。`with_version` 只写 YAML 的版本字段，保留其他元数据、正文和原有换行。

- `python tools/skill_versions.py --check` 显示各技能的应有版本，发现未同步项时返回 1。
- `python tools/skill_versions.py --write` 将应有版本写回入口。
- 正文提交后，打包前运行 `python tools/install_suite.py --write-source-receipt`，依次同步版本和文件摘要。单独提交同步结果不增加计数。发行包安装时读取随包版本，无需 Git。
