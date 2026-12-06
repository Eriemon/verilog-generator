---
name: readable-verilog-efinity-revision-control
description: Rebuild an Efinity project from controlled XML, IP settings, peripheral inputs and constraints, and check the requested stage outputs.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · 工程移交与干净重建

从可追踪的工程 XML、外设与 IP 输入重建 Efinity 工程，比较请求阶段的结果。

## 输入与适用范围

取得工程 XML、实际器件与 timing model、所用流程及目标阶段。先区分可再生的接口/IP 输出和必须保存的手工配置。

## 工程操作

1. 递归追踪引用的 HDL 文件清单、IP 的设置、板级接口配置、SDC 及其生成输入。记录工具写回的工程变化；在仅含受控文件的副本验证外部引用。
2. 先再生必要 IP 与接口约束，核对工程 XML 的实际引用，再用 efx_run.py 或 Windows 的 efx_run.bat 对有效 XML 运行 map、pnr 或 compile。最后一个阶段按用户目标确定。
3. 将本次工具退出状态、日志、时序报告和新产物对应到同一工程与角。比较输入与确定性结果；工程文件中的上次成功标志不能替代本次运行。

## 分清 Efinity 再生输入与一次性产物

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 工程 | 保存有效工程 XML、设计根、版图流程、时序模型以及直接和间接的 .f 源清单；检查工程根以外的公共模块。 | 工程 XML 的上次运行标志不足以证明新副本能编译。 |
| IP 与接口 | 保留 ip_info 引用的设置、初始化输入、接口生成源和最终采用的 SDC；记录何时产生 .peri.xml 与外设时序约束。 | 若接口生成阶段失败，先查缺件，不用旧 outflow 填补。 |
| 执行 | 按重建目标运行 map、pnr 或 compile，对照新日志及本轮工程基名，逐项比较资源、时序或确定性文件摘要。 | 位流已生成与硬件已运行分别验收。 |

### 证明可重建，而不只是可复制

在新目录依次恢复项目 XML、IP 原始配置和 Interface Designer 输入。独立记录 IP 生成、接口生成与后端编译的首个失败状态；若公共源不在项目根，明确由哪个清单将它加入构建。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
Select-String -LiteralPath $projectFile -Pattern 'design_file|peri_file|sdc_file|ip_src_file|instance_name'
```

## 执行入口

- [compare_rebuild.py](scripts/compare_rebuild.py)：从清单读取受控输入和确定性输出，逐项比较两套独立目录的内容。

命令形式（以实际工程输入替换占位符）：

```text
efx_run.py <工程.xml> --flow compile
```

## 验收与停止条件

给出重建入口、执行目录、再生先后和差异。位流生成与上板编程分别报告。

## 本技能示例

用 `$readable-verilog-efinity-revision-control 把当前 Efinity 项目 XML移交到新的工程目录，列出必须保留的输入，重建后比对器件、顶层、IP 和约束。` 调用。具体输入、正反例和复现命令见[独立重建及缺件、差异判定](examples/workflows.md)。

## 官方文档依据

- [Efinity Command-Line Interface User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-CLI)
