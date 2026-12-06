---
name: readable-verilog-manual
description: Author reproducible per-source implementation manuals and export confirmed RTL specifications and detailed engineering manuals from Markdown to PDF and binary Word DOC. Run after RTL verification as the default final stage of a design or for documentation-only requests.
metadata:
  version: "v1.0.5"
---

# 编写与出版工程手册

## 从最终源码形成两册

1. **列清单。** 读取确认版 spec、最终源文件、golden 和验证记录。运行 `python -m verilog_generator manual --work-dir <工程根>`，取得各源码的文档路径、摘要和待说明对象。说明镜像源路径，如 `scripts/run.ps1 → docs/scripts/run.ps1.md`。
2. **写到可复现。** 规格册按“功能 → 不同输入组合 → 逐拍波形 → 输出效果”写。逐文件手册解释所有功能、算法、分支优先级、边界、子模块连接、脚本函数与错误处理。用手册中的参数、初态、激励推演输出，与 golden/TB 对照后登记源码摘要。清单校验覆盖与版本，内容由作者核实；规格和实现矛盾时携反例交[总调度器](../readable-verilog-generator/SKILL.md)；需确认行为交[规格](../readable-verilog-spec/SKILL.md)，缺实测结论交[验证](../readable-verilog-verify/SKILL.md)补证。[逐文件写法与版式](references/source-manual.md)
3. **出版。** 完整任务重跑 dispatch；独立导出运行 `python -m verilog_generator manual --work-dir <工程根> --export --spec-md <确认的规格.md>`，多模块重复传 `--spec-md`。默认交付规格册和实现册（spec.md、manual.md 及各自 PDF、Word 97–2003 DOC），含逐文件说明、波形与摘要回执。最新规格同步到 `spec/spec.md`、`spec/spec.doc`、`spec/spec.pdf` 并随附媒体。
4. **验收。** 核对 `exported` 和实际文件，确认 DOC、PDF 已写入。Windows 默认用 Word；Linux 使用 Pandoc 和 LibreOffice Writer。检查内嵌波形及表格内外边框。表格与表头无底色；涉及启动和完成握手时，按相同采样沿把规格条款、手册描述和连续事务轨迹逐项对照。完整设计将两册路径与交付回执交[总调度器](../readable-verilog-generator/SKILL.md)核实完成；独立导出报告实际验证范围。

## Linux 导出

在 Linux 上从手册技能目录运行下面的命令，将交付目录中各份 Markdown 导出为同目录下的 DOC 和 PDF。图片路径相对于所属 Markdown。正式出版会自动调用这个入口。

```bash
bash scripts/manuals/export_documents.sh --check-dependencies
bash scripts/manuals/export_documents.sh "/path/to/交付目录"
```

系统需已提供 Bash、Python 3、Pandoc 和 LibreOffice Writer。脚本使用独立的临时 Writer 配置，保留嵌入的图片、居中的图段和表格内外边线。缺少工具或图像转换失败时报告具体错误。

## 导出出错时

- Windows 在同一会话运行 `pwsh -NoProfile -File "$skill/scripts/manuals/export_documents.ps1" -CheckDependencies`（$skill 为本技能目录）。探针试转标题和表格并探测后端；缺 ConvertFrom-Markdown 时用自带 Markdig，两者失败则修复 PowerShell 7。
- **Word 无法创建工作文件**：在同一 Harness 会话运行 `-CheckWordFolders`。若报 INetCache 拒绝写入，通过 Harness 正常审批为本次导出取得缓存写权限。若探针通过而 Word 启动超时，检查桌面是否有先前自动化实例遗留的工作文件弹窗，确认后重跑原命令。若用户另行指定，可使用已有的 LibreOffice 后端。
- **Word 启动或导入失败**：报告工作目录、COM 或导入错误；保留当前安装。仅用户明确指定时使用已安装的 LibreOffice。

**正文按动作分点。** 每点写触发条件、执行动作和可见结果，用实际状态名、数值或拍号。短值比较用表；多相位、长说明或大量空格的矩阵改为“每个状态一个小标题，下面按相位列动作与出口”。每张波形紧邻读图说明。
