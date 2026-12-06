---
name: readable-verilog-pds-ced-configurator
description: Generate a configurable reference project supplied by a PDS IP, verify the board and core options, and reopen the generated implementation project with its constraints.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · 参考设计选择、配置与生成

把有明确配置能力的参考设计落到指定目标，并说明生成的变体包含哪些实际功能。

## 选择入口与准备材料

以支持 Example Design 的 PDS 模型为起点，如 Logos2 HMIC_S。先确认模型支持的器件、接口组织、板级存储器配置及演练目标。

开始前应能定位：来源包/参考设计名称、支持器件或板卡、目标封装与板修订、模板可变选项、期望顶层/外设、目标终点与新输出目录。

## 工程操作

1. 在 IP Compiler 选择模型并填写实际配置，生成该模型提供的 Example Design。核对生成清单是否包含示例顶层、仿真台和实现工程，而不仅是 IP 包装文件。

2. 以 HMIC_S 为例，按用户手册从 pnr 目录定位随 IP 生成的 .pds 与 .fdc。按实际封装、bank、DDR 引脚和 PCB 走线重新核对物理约束；默认评估板管脚不能直接搬到另一板。

3. 先运行原示例的读写控制与 testbench，保存形成基准的 IP 描述与工程名。之后若改内存位宽或时钟，重新生成并核对 wrapper、约束与测试台宽度。

## 按观测结果处理

针对带实现工程的交付，把本轮生成根、计划和相对产物路径交给脚本。参数中的两个路径取自 IP 生成清单。

```powershell
python scripts/check_reference_variant.py $Plan $GeneratedRoot --project $RelativePds --constraints $RelativeFdc
```

两件产物缺一时该命令非零退出。路径与字段通过后在 PDS 中打开工程，核实顶层及实际启用的 FDC，并按需求执行到综合或布线。

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 目录中有类似例子但板卡不符 | 查官方支持列表、板级约束、存储拓扑及参考时钟。 | 只有相似演示时先记录适配缺口。 |
| 生成成功但关键功能没有出现 | 重新打开本轮输出，核对选择项、实例、寄存器/地址定义及实际被实现的顶层。 | 目录存在或旧位流不能证明变体生成正确。 |
| 变体无法实现 | 保留未修改基准与单项差异，区分模板生成、IP 依赖、物理约束与下游编译首错。 | 在请求的终点验收，下载与写板另行处理。 |

## 证据与验收

交付请求的示例变体和其生成证据；生成、仿真、实现和上板校准分别记录。

[check_reference_variant.py](scripts/check_reference_variant.py) 用于板卡预设、配置及新生成工程输入核对。在生成前记录要交付的板卡、外设选项和原生文件；从本轮生成的文本产物中选能区分变体的原生 XML 字段并填入计划。逐项核对根节点以及预期字段是否唯一；生成是否成功还需工具状态与新产物。 例子是原生文件的短节选，不是可直接实施的整板工程。真实比较须补板卡电气与约束原件、生成日志和用户要求的最后阶段。

## 本技能示例

调用 `$readable-verilog-pds-ced-configurator 为选定器件生成 HMIC_S 的可实现参考工程，核对 pnr 下的工程、接口和约束是否来自本轮。`。从技能目录打开[核对生成工程中的选项与产物](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附工程材料复核：

```shell
python scripts/check_reference_variant.py examples/expected.json examples/result
python scripts/check_reference_variant.py examples/wrong_target.json examples/result
```

第一条应输出每项字段的实际值且无差异；第二条故意使用另一个变体的身份字段，应报告缺少相应选项并非零退出。

## 官方文档依据

[Logos2 HMIC_S IP 用户指南：示例设计及调试接口](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf) · [PDS 官方软件与随附用户手册](https://www.pangomicro.com/resources/software/pds/)
