---
name: readable-verilog-lattice-simulate-rtl
description: Run an RTL testbench and distinguish compilation, library binding and functional failures using the current simulation transcript in Lattice Diamond, Radiant or iCEcube2.
metadata:
  version: "v1.0.0"
---

# Lattice · RTL 仿真与结果判定

选择 Lattice 工程对应的仿真源集与库，运行测试并核对要求的阶段。

## 输入与适用范围

确认 Diamond、Radiant 或 iCEcube2，以及活动设计、testbench、IP 核、模型类型及是否需要实现后延迟信息。

## 工程操作

1. Diamond 从活动 implementation 的 Simulation Wizard 导出或选择仿真工程；Radiant 在向导中指定 RTL 或对应网表阶段；iCEcube2 按所选器件和前端/后端输出准备模型。
2. 将原语/IP 模型、生成文件与测试顶层按当前库顺序编入工作区。若只有实现后仿真失败，先查网表、SDF 实例和时间单位，再定位数据失配。
3. 运行到用户指定的结束条件，把编译/展开错误与功能错误分别取证；复跑时保持同一实现、宏与刺激。

## 识别活动测试根与模型层级

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| RTL | 从 Diamond/Radiant 向导或 iCEcube2 工程仿真配置取源集和逻辑库。检查包含定义、库映射、初始化文件和运行目录。 | 若工具装载的是示例 testbench 而非请求用例，先报告根错误。 |
| 网表 | 综合或布局后仿真使用相应阶段的结构网表与原语库，延迟验证还要核对 SDF 层次和标注日志。 | 混入行为模块可能遮蔽缺失的原语，须按阶段建立独立工作库。 |
| 结果 | 使用相同事务记录第一个期望/实测分歧。仅 RTL 通过时保留实现后模型未知的边界。 | 时序警告或 Fatal 即使出现在普通结束消息后，也须按当前运行日志解释。 |

### 选择能判定功能的观测点

确定仿真编译的是行为模型、综合网表还是后布局网表。由当前实现找到相应库及延迟标注，记录测试台实际绑定的实例；若波形正常但没有预期终止事件，结论仍停在已执行的激励。

## 执行入口

- [run_simulation.py](scripts/run_simulation.py)：用 Icarus 按给定源顺序编译并运行自检台，核对退出状态和测试指定的整行终止标记。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/run_simulation.py --top <测试顶层> --pass-line "<完整终止行>" <设计源> <测试台>
```

## 验收与停止条件

交付软件、设计/测试根、仿真阶段、原始日志与首错或完成标志。

## 本技能示例

用 `$readable-verilog-lattice-simulate-rtl 复现当前 Radiant 工程及其活动实现中首笔读回不符的问题，使用当前 IP 模型和测试顶层，给出第一处失配的采样沿。` 调用。具体输入、正反例和复现命令见[仿真命令、通过用例与首错复现](examples/workflows.md)。

## 官方文档依据

- [Diamond 工程与约束文档](https://www.latticesemi.com/Products/DesignSoftwareAndIP/FPGAandLDS/LatticeDiamond)
- [Radiant 工程与约束文档](https://www.latticesemi.com/radiant)
- [iCEcube2 用户指南与时序文档入口](https://www.latticesemi.com/iCEcube2)
