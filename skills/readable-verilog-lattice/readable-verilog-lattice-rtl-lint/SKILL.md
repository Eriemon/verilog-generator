---
name: readable-verilog-lattice-rtl-lint
description: Run native RTL design-rule checks on supported Lattice front ends, trace findings to source, and distinguish open issues, reviewed waivers and incomplete scans.
metadata:
  version: "v1.0.0"
---

# Lattice · RTL 设计规则检查

对综合前 RTL 运行可定位到源码的规则检查，并验证修复或豁免的证据。

## 选择入口与准备材料

先确认目标是 RTL 静态规则。Radiant 选择有独立 DRC 的 LSE 前端；Diamond 的 HDL 分析视图可报告 lint-like RTL 规则。iCEcube2 只有综合消息时不能将其标为等效独立 lint。

开始前应能定位：前端、活动实现、源集与包含路径、宏、顶层、规则配置、原生报告、修复前后输入以及豁免依据。

## 工程操作

1. 从活动 implementation 取得顶层、源集、宏、包含路径及 LSE 的综合配置；记录启用的规则。Radiant LSE 的原生选项为 -drc，规则配置按该安装帮助的 -drc_cfg 核实。

2. 在工程副本用已有 LSE 调用和本技能 DRC 脚本运行；保存原始消息及该次报告。Diamond 按教程的 HDL Diagram/分析视图查看带规则标记的模块，交叉定位真实声明和驱动。

3. 按规则、文件、行/层次去重，分清组合环、时钟边界、黑盒相关结果及解析错误。每个豁免只绑定对应发现并给出设计理由。修改后用相同源集与规则重跑。

LSE 工程中可执行 `synthesis -f <前端工程.prj> -drc`；只在工程副本中使用对应前端生成的 .prj 和相同宏/源清单。GUI 中复制原始命令及规则配置，检查本次出现的规则与源行。

```text
synthesis -f <当前 LSE 工程.prj> -drc
```

## 原生入口操作示例

在 Radiant 使用 LSE 的工程中找到当前综合生成的 `.prj`。从原综合工作目录执行，传入脚本路径、该 `.prj` 及尚未存在的日志路径。如果成功启动但报告无启用规则或被检查的顶层错误，规则检查仍未验收。 [run_lse_drc.py](scripts/run_lse_drc.py)

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 报告空白 | 核对工具实际接收了 RTL、规则已开启、扫描完成，排除语法失败或错选顶层。 | 缺少运行完成和源覆盖证据时不能宣布零问题。 |
| 告警指到生成代码 | 定位父实例、配置及产生问题的源类型；核对是否应从 IP 配置修复，在原报告保留诊断。 | 不能删除生成文件中的消息来代表已修复。 |
| 同类告警很多 | 按规则和驱动根因归类，保留每个受影响实例。修复后对照相同规则集；豁免须有理由和范围。 | 报告新增、消失和仍开放项，区分工具提示与真实行为。 |

## 证据与验收

未加载全部源、规则未启用或流程未完成，应返回证据不足。原生未发现规则违例不代替仿真、CDC 或时序签核。

[check_lint_report.py](scripts/check_lint_report.py) 用于规则级发现、豁免与完成状态。以真实 LSE DRC 或 Diamond RTL 规则报告为权威输入。为每条发现保留原始 rule、severity、源码位置及条件，另存归一的审查清单。教学编号只是占位符，不表示某条原厂规则。 必须复查原始报告和变更前后的规则设置。不能仅降低严重度、关闭规则或从清单中删除消息来宣称修复。

## 本技能示例

调用 `$readable-verilog-lattice-rtl-lint 用活动 Radiant LSE 工程执行 RTL DRC，列出实际启用的规则，将每个未处理项定位到文件与行。`。从技能目录打开[保留原生规则与源位置，检查未处理项](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附工程材料复核：

```shell
python scripts/check_lint_report.py examples/reviewed.json
python scripts/check_lint_report.py examples/open.json
```

第一条返回一个有依据的豁免和空 open 列表；第二条同一发现没有处理结论，应非零退出。若 native scan 未完成，不会把空清单当通过。

## 官方文档依据

[Radiant 用户指南：LSE RTL DRC 选项](https://www.latticesemi.com/api/document/download?id=54973#page=196) · [Diamond 教程：HDL 分析与 RTL 规则](https://www.latticesemi.com/api/document/download?id=50434#page=20)
