---
name: readable-verilog-libero-ced-configurator
description: Generate and verify a supported Libero kit reference-design variant. Check board identity, permitted configuration arguments and resulting peripherals and constraints.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · 参考设计选择、配置与生成

把有明确配置能力的参考设计落到指定目标，并说明生成的变体包含哪些实际功能。

## 选择入口与准备材料

适用于厂商生态提供可参数化建项 Tcl 的套件参考设计，例如 Icicle Kit。确认具体套件、目标器件修订、可选外设、MSS 及所需软件交付。

开始前应能定位：来源包/参考设计名称、支持器件或板卡、目标封装与板修订、模板可变选项、期望顶层/外设、目标终点与新输出目录。

## 工程操作

1. 从参考工程的说明和顶层 Tcl 读取支持的 SCRIPT_ARGS，按实际板卡选择一个合法组合，保留原脚本与基准参数。核对选项是否包含 PROGRAM 等会产生额外动作的开关。

2. 在空副本用 Libero 打开经过审阅的参考设计生成入口。读取实际生成的 MSS 配置、SmartDesign 实例、顶层端口、PDC/SDC 及各阶段关联，确认没有沿用别的板卡目标。

3. 先构建基准配置再只改变一个支持的选项，比较地址映射、外部连接与软件配置。仅请求实例化时不要选择带自动编程的组合。

在 Icicle Kit 参考设计的工作副本中使用原工程入口。参数按所选发行包的说明填写，选项不应隐式包含下载。

```text
libero SCRIPT:MPFS_ICICLE_KIT_REFERENCE_DESIGN.tcl SCRIPT_ARGS:<该工程支持的选项组合>
```

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 目录中有类似例子但板卡不符 | 查官方支持列表、板级约束、存储拓扑及参考时钟。 | 只有相似演示时先记录适配缺口。 |
| 生成成功但关键功能没有出现 | 重新打开本轮输出，核对选择项、实例、寄存器/地址定义及实际被实现的顶层。 | 目录存在或旧位流不能证明变体生成正确。 |
| 变体无法实现 | 保留未修改基准与单项差异，区分模板生成、IP 依赖、物理约束与下游编译首错。 | 在请求的终点验收，下载与写板另行处理。 |

## 证据与验收

记录输入选项、板卡、生成工程与后续阶段。独立核配置不能替代系统级参考工程验收。

[check_reference_variant.py](scripts/check_reference_variant.py) 用于板卡预设、配置及新生成工程输入核对。在生成前记录要交付的板卡、外设选项和原生文件；从本轮生成的文本产物中选能区分变体的内容并填入计划。只把输入指纹用作追溯，生成是否成功还需工具状态与新产物。 例子是原生文件的短节选，不是可直接实施的整板工程。真实比较须补板卡电气与约束原件、生成日志和用户要求的最后阶段。

## 本技能示例

调用 `$readable-verilog-libero-ced-configurator 为 Icicle Kit 生成 I2C_LOOPBACK 变体，指出 I2C1 路由和顶层双向缓冲的工程依据。`。从技能目录打开[核对生成工程中的选项与产物](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附工程材料复核：

```shell
python scripts/check_reference_variant.py examples/expected.json examples/result
python scripts/check_reference_variant.py examples/wrong_target.json examples/result
```

第一条应逐文件输出摘要且无差异；第二条故意使用另一个变体的身份字段，应报告缺少相应选项并非零退出。

## 官方文档依据

[Microchip 官方 Icicle Kit 工程与生成选项](https://github.com/polarfire-soc/icicle-kit-reference-design) · [Libero Design Flow：Debug Design 与 Identify](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/GUID-379E48FA-E0B8-467F-9C7B-F8731AB58130.html)
