---
name: readable-verilog-pds-revision-control
description: Use when exporting or replaying a Pango PDS project in a new directory and verifying that the declared sources, constraints, IP files, and initialization data reproduce the requested build stage.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · 工程移交与干净重建

提取 PDS 工程的再生输入，重放目标流程并比较独立构建结果。

## 输入与适用范围

确认已有 GUI 工程或 Tcl 工程、目标器件/顶层、需重建的最后动作和可比较的基准产物。

## 工程操作

1. 从 GUI 工程 Tcl Console 导出需要的 flow，或复用受控的建项 Tcl。核对脚本中实际读入的 FDC、HDL、IP 描述、生成源和初始化数据；记录工程根与各脚本实际运行目录。
2. 把可维护输入移交到空目录，按 IP、子模块、上层工程顺序恢复。调用 pds_shell 重放需求内的阶段；从实时日志核对准确的 Process 完成行及本轮目标文件。
3. 比较两次输入清单和目标条件；带时间戳的输出按报告字段复核。若失败，指出最早缺件、失败的原生命令或缺失的期望产物。

## 确保干净重建没有借用基准目录的产物

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 导出边界 | 在 GUI 工程 Tcl Console 导出所需流程，或取得受控建项 Tcl，区分脚本中的相对路径和启动目录。 | 若脚本需要访问工作副本之外的用户文件，先声明来源与移交方式。 |
| 间接依赖 | 追踪 IDF、其 file_list、INIT_FILE 和包含目录。对可再生组件保留模型参数和生成顺序；不能再生的文件按二进制输入记录摘要。 | 只保留生成目录却漏保存初始化源，会造成综合/仿真行为不一致。 |
| 阶段成功 | 在新目录检查原生 Process 完成动作、错误与请求的具体新文件。不要将输入文件自己作为期望产物。 | 资源或时序报告变动时先核对配置与目标，再解释实现差异。 |

### 证明可重建，而不只是可复制

把导出 Tcl 本身的相对路径与 Tcl 内源文件相对于运行目录的路径分别记录。将工程复制到清洁目录执行，先核对实际输入和根模块，再比较指定阶段的产物；把缺源与陈旧输出分开报告。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
Select-String -LiteralPath $projectFile -Pattern '_file|_ip_source_item|_ip ' 
Select-String -LiteralPath $idfFile -Pattern 'pathname=|INIT_FILE' -Context 0,1
```

## 执行入口

- [rebuild_project.py](scripts/rebuild_project.py)：把显式列出的输入复制到新目录并重放导出 Tcl，核对指定动作和新产物。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/rebuild_project.py --source <源目录> --work <新目录> --script <相对脚本> --input <相对输入> --action <阶段> --artifact <预期产物>
```

## 验收与停止条件

交付重建脚本、完整间接输入、最后成功阶段、可追踪产物及基准差异。

## 本技能示例

用 `$readable-verilog-pds-revision-control 把当前 .pds 工程移交到新的工程目录，列出必须保留的输入，重建后比对器件、顶层、IP 和约束。` 调用。具体输入、正反例和复现命令见[独立重建及缺件、差异判定](examples/workflows.md)。

## 官方文档依据

- [HMIC_S IP 用户指南，Output Files after IP Generation](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf#page=25)
- [PDS 官方软件及随附手册入口](https://www.pangomicro.com/resources/software/pds/)
