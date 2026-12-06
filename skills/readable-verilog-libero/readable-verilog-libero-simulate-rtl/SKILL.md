---
name: readable-verilog-libero-simulate-rtl
description: Run an RTL testbench and distinguish compilation, library binding and functional failures using the current simulation transcript in Microchip Libero SoC.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · RTL 仿真与结果判定

运行 Libero 工程的功能或实现后仿真，确认实际验证的设计根与模型。

## 输入与适用范围

从当前设计验证阶段确定 testbench、DUT、SmartDesign 与 Catalog 组件、库映射和停止条件。

## 工程操作

1. 预综合仿真加载生成的设计包装、所需模型与用户源；布局后仿真另取本轮结构网表，时序用例核对 SDF 文件与实例范围。
2. 在项目指定的模拟器中检查实际加载的库和顶层。若测试台等待事件不结束，定位首个未满足的时钟、复位释放或组件初始化条件。
3. 用测试自己的断言或终止标志判断是否完成；按失败阶段记录行号、层次或首次分歧的波形。

## 从 Libero 设计根追到模拟器真正加载的对象

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 预综合 | 取得关联的测试台与生成组件清单，检查模拟器实际加载的测试顶层、IP 模型、器件库与初始化数据。 | 设计根正确却测试根错误时，日志结束不能作为本用例结果。 |
| 布局后 | 确认结构网表来自同一次布局结果，时序仿真检查 SDF 作用层次与成功标注范围。 | RTL 与网表输入不能在同一库重复声明并相互遮蔽。 |
| 诊断 | 若在组件初始化处挂起，记录未满足的事件、复位和时间单位；再比较行为模型和生成模型下第一笔事务。 | 仿真超时、断言失败、正常自检结束分别记录状态。 |

### 选择能判定功能的观测点

按请求选择预综合或布局后仿真，记录实际加载的模块和延迟标注。先检查宏单元的库映射，再从复位释放后的一笔有效事务判断错误来源于模型、时序还是测试驱动。

## 执行入口

- [run_simulation.py](scripts/run_simulation.py)：用 Icarus 按给定源顺序编译并运行自检台，核对退出状态和测试指定的整行终止标记。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/run_simulation.py --top <测试顶层> --pass-line "<完整终止行>" <设计源> <测试台>
```

## 验收与停止条件

返回工具入口、运行阶段、模型来源和结果。测试台编译成功而设计尚未加载时，不作功能结论。

## 本技能示例

用 `$readable-verilog-libero-simulate-rtl 复现当前 Libero 工程与活动根中首笔读回不符的问题，使用当前 IP 模型和测试顶层，给出第一处失配的采样沿。` 调用。具体输入、正反例和复现命令见[仿真命令、通过用例与首错复现](examples/workflows.md)。

## 官方文档依据

- [Libero：创建设计、配置组件与仿真源](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/GUID-BA52F539-E830-4341-B5FA-D07408FE99BC.html)
- [Libero SoC 官方帮助](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/index.html)
