---
name: readable-verilog-manual
description: Author reproducible per-source implementation manuals and export confirmed RTL specifications and detailed engineering manuals from Markdown to PDF and binary Word DOC. Run after RTL verification as the default final stage of a design or for documentation-only requests.
metadata:
  version: "v1.0.6"
---

# 编写与出版工程手册

## 验证与实现结果

出版前按[已有结果清单](references/design-manual.md#按已有结果补齐手册)盘点资料。仅补文档时使用 manual 入口，不自动运行仿真、综合或实现。

1. **核实来源。** 核对版本、顶层、参数、器件、工具及运行条件。已有且可核实的结果写入总册，缺失或不适用的项目不虚构。来源冲突立即交总调度。
2. **说明验证。** 写明环境、Testbench 结构、激励、参考模型和自检。逐场景比较预期与实测，说明判定、边界及未验证行为。
3. **分析覆盖率。** 引用前按[覆盖率核查规范](../readable-verilog-verify/references/coverage-review.md)复核。发现 `coverage_review`、异常或依据不足时交 Verify 核查。保留原值，分别解释各项的范围、核查依据、未覆盖原因及对验收的影响。资料不足标“待核查”，不改写仿真判定。
4. **对比实现。** 分阶段报告约束、逻辑与接口资源、建立与保持检查、违例和关键路径。区分目标频率、工具报告、内部估算 Fmax 与实际验证频率。
5. **解释结果。** 按[报告判读和表格生成规则](references/design-manual.md#实验结果的组织与判读)，结合设计结构说明原因、适用条件和限制。路径和复现命令集中放入附录。所有表头和数据单元格水平、垂直居中。

## 从最终源码形成两册

按[完整设计手册](references/design-manual.md)独立编写工程 `docs/manual.md`。先使读者能接线、例化和完成一次操作，再解释设计、状态与时序，最后用实际验证场景复核。确认版规格、总册、逐文件说明分别维护。总册和独立说明各自按 IEEE 编号引用。总册不得由源码说明拼接。

1. **列清单。** 运行 `python -m verilog_generator manual --work-dir <工程根>`。读取 design_manual 的文档位置、设计摘要和缺项，files 列出逐源码说明及对象。按当前设计、规格与报告逐项核实后登记摘要。
2. **独立编写。** 总册按实际设计选用接口图、架构图、状态转移图、波形和输入输出表。按[逐文件规范](references/source-manual.md)另写源码说明，解释所有功能、连接、分支优先级、算法、边界、脚本函数和失败处理。用实际参数、初态和激励推演输出，与 golden 和 TB 核对。冲突交[总调度](../readable-verilog-generator/SKILL.md)，待确认行为交[规格](../readable-verilog-spec/SKILL.md)，实测缺口交[验证](../readable-verilog-verify/SKILL.md)。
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
