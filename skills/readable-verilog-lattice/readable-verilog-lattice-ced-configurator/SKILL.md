---
name: readable-verilog-lattice-ced-configurator
description: Select a board or system template in Lattice Propel, generate a supported variant and verify the resulting system, device and board-level implementation inputs.
metadata:
  version: "v1.0.0"
---

# Lattice · 参考设计选择、配置与生成

把有明确配置能力的参考设计落到指定目标，并说明生成的变体包含哪些实际功能。

## 选择入口与准备材料

限定到 Propel Builder 提供模板和匹配目标板的工程；先明确实际器件、开发板、处理器/外设需求与下游 Diamond 或 Radiant 工程。

开始前应能定位：来源包/参考设计名称、支持器件或板卡、目标封装与板修订、模板可变选项、期望顶层/外设、目标终点与新输出目录。

## 工程操作

1. 新建系统时在 Templates 中选择目标模板和 board，核对预置器件、时钟、外设及地址。若只能找到 Empty Project，则属于从零组装而非套用已配置模板。

2. 在副本保存初始系统，记录模板名称、实例参数和板级 I/O；替换器件或外设前先确认模板对目标系列支持。

3. 生成系统及下游项目，核对 wrapper、地址表及目标工程关联。用基准与修改后的同一业务事务验证区别，缺失的处理器软件或初始化数据单独登记。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 目录中有类似例子但板卡不符 | 查官方支持列表、板级约束、存储拓扑及参考时钟。 | 只有相似演示时先记录适配缺口。 |
| 生成成功但关键功能没有出现 | 重新打开本轮输出，核对选择项、实例、寄存器/地址定义及实际被实现的顶层。 | 目录存在或旧位流不能证明变体生成正确。 |
| 变体无法实现 | 保留未修改基准与单项差异，区分模板生成、IP 依赖、物理约束与下游编译首错。 | 在请求的终点验收，下载与写板另行处理。 |

## 证据与验收

iCEcube2 的固定示例和普通空项目不等同于 Propel 模板。交付配置选择与实际生成的下一阶段输入。

[check_reference_variant.py](scripts/check_reference_variant.py) 用于板卡预设、配置及新生成工程输入核对。在生成前记录要交付的板卡、外设选项和原生文件；从本轮生成的文本产物中选能区分变体的原生 XML 字段并填入计划。逐项核对根节点以及预期字段是否唯一；生成是否成功还需工具状态与新产物。 例子是原生文件的短节选，不是可直接实施的整板工程。真实比较须补板卡电气与约束原件、生成日志和用户要求的最后阶段。

## 本技能示例

调用 `$readable-verilog-lattice-ced-configurator 用 Propel 选择当前板卡的系统模板，列出目标器件、模板外设和生成的系统入口。`。从技能目录打开[核对生成工程中的选项与产物](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附工程材料复核：

```shell
python scripts/check_reference_variant.py examples/expected.json examples/result
python scripts/check_reference_variant.py examples/wrong_target.json examples/result
```

第一条应输出每项字段的实际值且无差异；第二条故意使用另一个变体的身份字段，应报告缺少相应选项并非零退出。

## 官方文档依据

[Propel Builder 用户指南：模板、系统连接及生成](https://www.latticesemi.com/api/document/download?id=54644)
