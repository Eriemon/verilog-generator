---
name: readable-verilog-fuxi-simulate-rtl
description: Run an RTL testbench and distinguish compilation, library binding and functional failures using the current simulation transcript in Hercules Microelectronics Fuxi.
metadata:
  version: "v1.0.0"
---

# 京微齐力 Fuxi · RTL 仿真与结果判定

从 Fuxi 工程的真实源集建立或重放功能仿真，定位模型与行为差异。

## 输入与适用范围

取得 HPR、实际设计与测试顶层、Fuxi IP Wizard 生成文件、对应器件库、宏和测试时序要求。

## 工程操作

1. 先确定纯 RTL 或含原生 IP 的入口。在 ModelSim 中按工程脚本准备库映射，在其工作目录编译依赖和自检台；记录工具选用的真实模块。
2. 若缺失生成包装下的辅助模块，追到生成清单；若展开成功但事件不发生，依次检查输入时钟、复位、使能和锁定/状态条件。
3. 使用已定义的结束条件运行；保留首次失配时刻、输入、状态及期望输出。更换模型对照时保持激励相同。

## 按 HPR 源层次复放目标模拟器

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 输入 | 从 `.hpr` 确认真实顶层与设计源，另定测试顶层；按所选器件和 IP 清单加入 ModelSim 模型。 | 缺 wrapper 下的辅助检测模块时，先回到此次 IP 生成目录。 |
| 检查运行 | 记录 clk、复位与准备状态，再逐拍对有效事务核对。对于时钟 IP，要分别看到参考钟、输出边沿及后续逻辑释放，而不只看 locked。 | 没有有效事件时停止并说明卡在哪个等待条件。 |
| 用例验收 | 行为模型和厂商模型可用相同激励作对照，分别记录所加载的模块和首处分叉。 | 只测试了替身时不报告 Fuxi 生成核已通过。 |

### 选择能判定功能的观测点

先从 HPR 筛选设计文件，再以测试台为仿真根。对于 PLL 等模型，记录时钟、复位释放和锁定事件；若模型根本未加载，应定位库绑定，若锁定后输出仍错再比较第一笔事务。

## 执行入口

- [run_simulation.py](scripts/run_simulation.py)：用 Icarus 按给定源顺序编译并运行自检台，核对退出状态和测试指定的整行终止标记。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/run_simulation.py --top <测试顶层> --pass-line "<完整终止行>" <设计源> <测试台>
```

## 验收与停止条件

标明已验证的模型与阶段；时钟核、协议核和存储核应分别使用与功能匹配的判据。

## 本技能示例

用 `$readable-verilog-fuxi-simulate-rtl 复现当前 .hpr 工程中首笔读回不符的问题，使用当前 IP 模型和测试顶层，给出第一处失配的采样沿。` 调用。具体输入、正反例和复现命令见[仿真命令、通过用例与首错复现](examples/workflows.md)。

## 官方文档依据

- [京微齐力 Fuxi 官方产品说明](https://www.hercules-micro.com/index/index/core?id=12)
- [京微齐力 FIFO 用户指南：生成模型与仿真](https://www.hercules-micro.com/public/uploads/20230129/06cc8f6b550bc158e9fb9bfa0117268f.pdf#page=25)
