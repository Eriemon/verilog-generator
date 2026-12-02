---
name: readable-verilog-manual
description: Author reproducible per-source implementation manuals and export confirmed RTL specifications and detailed engineering manuals from Markdown to PDF and binary Word DOC. Use at final delivery or for documentation-only requests.
---

# 编写与交付工程手册

导出前可运行 `pwsh -NoProfile -File "$skill/scripts/manuals/export_documents.ps1" -CheckDependencies`（$skill 为本技能目录）。脚本试转标题与表格；缺少 ConvertFrom-Markdown 时使用 PowerShell 自带的 Markdig。若两者都失败，修复 PowerShell 7 后重试。Word 或 Writer 的探测结果仅表示发现后端，正式交付以生成的 DOC 和 PDF 为准。

遇到“Word 无法创建工作文件”时，在报错的同一会话运行 `pwsh -NoProfile -File "$skill/scripts/manuals/export_documents.ps1" -CheckWordFolders`，`$skill` 为本技能目录。它会实测当前进程的 TEMP/TMP 和当前用户的 INetCache/Content.Word，返回失败路径。普通桌面终端通过而受限会话失败时，可在可写的普通桌面终端对同一工程重新导出。已有 LibreOffice Writer 时，设置 `$env:READABLE_VERILOG_DOC_BACKEND='LibreOffice'` 可以直接用无界面后端。诊断成功仅表示被测目录可写。

遇到“Word 未能引发事件”时，直接重跑第 4 步的正式导出。Word 打开 HTML 抛错后，Auto 有 Writer 时切换到 Writer；只有 Word 可用或指定 Word 时，改用空白文档导入 HTML。若两次均失败，报告中的 Open 和 InsertFile 错误可用于区分故障位置。以导出命令返回 `exported` 及 DOC、PDF 实际产物作为验收依据。

正式规格由发布器同步到工程根 `spec/spec.md`、`spec/spec.doc`、`spec/spec.pdf`，保留配套媒体。逐源码说明仍按路径镜像，入口脚本 `scripts/run.ps1` 对应 `docs/scripts/run.ps1.md`。

规格册按“功能 → 不同输入组合 → 逐拍波形 → 输出效果”组织。出版时逐图检查位置和尺寸，并确认每张表及表头均无底色、水平居中。按[写法与出版版式](references/source-manual.md)处理，使用本技能自带的转换脚本。

1. 读取确认版 spec.md 或各模块规格稿、最终源清单、源码、golden 与验证记录。运行 `python -m verilog_generator manual --work-dir <工程根>`，取得每个源文件对应的 Markdown 路径、当前摘要和需说明的对象。命令创建文档子目录。
2. 按[逐文件手册写法](references/source-manual.md)撰写或修订每一份说明。从输入、状态和输出解释全部实际功能，写清能据此独立实现的算法、优先级、边界和验证例。逐项回看源码后记录本次摘要。发现规格与代码不一致就列出反例，交总技能处理，修复后再出版。
3. 复核可复现性：用手册中的参数、初态和激励独立推演关键输出，和实际 golden/TB 比较。读者还必须能找到每个控制分支、子模块连接、脚本函数和失败处理的实施依据。自动清单只验证覆盖和版本，剩余内容由本技能实质审阅。
4. 完整流程重跑 dispatch；独立导出使用 `python -m verilog_generator manual --work-dir <工程根> --export --spec-md <确认的规格.md>`，多模块可重复指定规格稿。工具汇总 spec.md、manual.md，输出两册和逐文件的 PDF 及 Word 97–2003 DOC，保留波形资源与源文件摘要回执。对交付版查看分页、中文、表格、代码段和波形，再说明验证范围。
