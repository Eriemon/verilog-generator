---
name: readable-verilog-gowin-ced-configurator
description: Select a supported Gowin configurable reference design, choose a board-compatible variant and verify the generated project, peripheral selection and constraints.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · 参考设计选择、配置与生成

把有明确配置能力的参考设计落到指定目标，并说明生成的变体包含哪些实际功能。

## 选择入口与准备材料

本入口针对厂商给出板卡参考工程并支持配置软核外设的流程。先确认板卡订货号、外设需求、存储布局与软件映像来源。

开始前应能定位：来源包/参考设计名称、支持器件或板卡、目标封装与板修订、模板可变选项、期望顶层/外设、目标终点与新输出目录。

## 工程操作

1. 在 PicoRV32 参考设计包中选与目标板匹配的 FPGA_RefDesign，核对 GPRJ 的器件、封装、CST、SDC 和时钟。另行保存原始工程作为基准。

2. 在硬件配置中选择需要的 Wishbone 外设或外部接口，记录已启用外设的配置，生成硬件模块并读回顶层端口。若功能变更影响中断、地址或存储容量，同步核对软件工程及镜像。

3. 先在板卡副本完成综合与布线，检查新的 FS、资源和时序。换板时重绑 I/O；仅调整工程设置不足以证明与目标板可连接。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 目录中有类似例子但板卡不符 | 查官方支持列表、板级约束、存储拓扑及参考时钟。 | 只有相似演示时先记录适配缺口。 |
| 生成成功但关键功能没有出现 | 重新打开本轮输出，核对选择项、实例、寄存器/地址定义及实际被实现的顶层。 | 目录存在或旧位流不能证明变体生成正确。 |
| 变体无法实现 | 保留未修改基准与单项差异，区分模板生成、IP 依赖、物理约束与下游编译首错。 | 在请求的终点验收，下载与写板另行处理。 |

## 证据与验收

GMD 的软件编译与 FPGA 逻辑生成分别验收；此入口不宣称可拼装任意独立 IP。

[check_reference_variant.py](scripts/check_reference_variant.py) 用于板卡预设、配置及新生成工程输入核对。在生成前记录要交付的板卡、外设选项和原生文件；从本轮生成的文本产物中选能区分变体的原生 XML 字段并填入计划。逐项核对根节点以及预期字段是否唯一；生成是否成功还需工具状态与新产物。 例子是原生文件的短节选，不是可直接实施的整板工程。真实比较须补板卡电气与约束原件、生成日志和用户要求的最后阶段。

## 本技能示例

调用 `$readable-verilog-gowin-ced-configurator 为当前板卡选择 PicoRV32 参考设计，生成需要的外设变体，并核对生成的顶层与板级约束。`。从技能目录打开[核对生成工程中的选项与产物](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附工程材料复核：

```shell
python scripts/check_reference_variant.py examples/expected.json examples/result
python scripts/check_reference_variant.py examples/wrong_target.json examples/result
```

第一条应输出每项字段的实际值且无差异；第二条故意使用另一个变体的身份字段，应报告缺少相应选项并非零退出。

## 官方文档依据

[Gowin PicoRV32 IP 与参考设计](https://www.gowinsemi.com/en/support/ip_detail/46/) · [PicoRV32 硬件配置指南](https://www.gowinsemi.com/upload/database_doc/872/document/69b860af60197.pdf)
