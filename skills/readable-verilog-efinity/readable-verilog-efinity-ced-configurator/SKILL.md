---
name: readable-verilog-efinity-ced-configurator
description: Generate a board-compatible reference project from an Efinity IP that supplies an example design. Verify target, interface configuration, project inputs and requested flow stage.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · 参考设计选择、配置与生成

把有明确配置能力的参考设计落到指定目标，并说明生成的变体包含哪些实际功能。

## 选择入口与准备材料

选择官方明确提供 example design 的 IP 和开发板。收集器件、可用参考时钟、板级接口和需要验证的配置；例如 Ethernet 10G MAC 的板级示例由 IP Manager 生成。

开始前应能定位：来源包/参考设计名称、支持器件或板卡、目标封装与板修订、模板可变选项、期望顶层/外设、目标终点与新输出目录。

## 工程操作

1. 在对应 IP 配置页选择与板卡支持列表相符的实现、接口模式和 example design 输出，记录实例配置与选定板卡。没有示例生成选项的核转回单 IP 配置流程。

2. 在新目录保留生成的工程 XML、外设配置、RTL、时钟/物理约束及测试入口。区分示例顶层与实际业务顶层，核对板载端口和目标速率。

3. 先构建未改的基准，再修改一项支持的参数并重新生成。比对工程目标、实际顶层及生成文件；约束不适配时先停在板级映射，不继续用错误引脚生成可用结论。

生成样例后在该样例的工程根目录启动基准编译。Windows 使用 efx_run.bat。

```text
efx_run.py <生成的工程.xml> --flow compile
```

## 按观测结果处理

Sapphire RV32 的 AXI4 参考工程提供另一种入口。按开发板选取对应 RTL 目录，重新打开生成工程并核对 PLL、SDC 及 I/O 分配。对照参考设计文档中的例外项，区分从本次向导传入的设置和示例本身固定的连接。

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 目录中有类似例子但板卡不符 | 查官方支持列表、板级约束、存储拓扑及参考时钟。 | 只有相似演示时先记录适配缺口。 |
| 生成成功但关键功能没有出现 | 重新打开本轮输出，核对选择项、实例、寄存器/地址定义及实际被实现的顶层。 | 目录存在或旧位流不能证明变体生成正确。 |
| 变体无法实现 | 保留未修改基准与单项差异，区分模板生成、IP 依赖、物理约束与下游编译首错。 | 在请求的终点验收，下载与写板另行处理。 |

## 证据与验收

参考工程能生成、能编译和在指定板卡通过功能演示分别验收；只要求建项时交付到工程生成。

[check_reference_variant.py](scripts/check_reference_variant.py) 用于板卡预设、配置及新生成工程输入核对。在生成前记录要交付的板卡、外设选项和原生文件；从本轮生成的文本产物中选能区分变体的原生 XML 字段并填入计划。逐项核对根节点以及预期字段是否唯一；生成是否成功还需工具状态与新产物。 例子是原生文件的短节选，不是可直接实施的整板工程。真实比较须补板卡电气与约束原件、生成日志和用户要求的最后阶段。

## 本技能示例

调用 `$readable-verilog-efinity-ced-configurator 从 10G MAC 的参考设计选项生成与当前板卡匹配的工程，说明选定的接口模式在哪个输出文件生效。`。从技能目录打开[核对生成工程中的选项与产物](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附工程材料复核：

```shell
python scripts/check_reference_variant.py examples/expected.json examples/result
python scripts/check_reference_variant.py examples/wrong_target.json examples/result
```

第一条应输出每项字段的实际值且无差异；第二条故意使用另一个变体的身份字段，应报告缺少相应选项并非零退出。

## 官方文档依据

[Sapphire RV32 官方示例生成规则与板级输入](https://www.efinixinc.com/docs-html/rv32-sapphire-ug/topics/riscv-hw-example-axi4-sapphire.html)

[10G MAC 核及可选板级示例](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=ETHERNET-10G-MAC-CORE) · [Efinity Software User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE)
