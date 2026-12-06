---
name: readable-verilog-td-simulate-rtl
description: Run or diagnose RTL simulation for Anlogic TangDynasty designs using the appropriate device models, library mappings and testbench.
metadata:
  version: "v1.0.0"
---

# 安路 TD · RTL 仿真与结果判定

建立或复放 TD 工程的 RTL 功能仿真，区分源文件编译、库绑定和运行时失配。

## 输入与适用范围

确定 DUT 与测试顶层、设计/仿真源、宏、初始化文件、器件系列、时间单位和测试完成判据。已有 transcript 先读记录。

## 工程操作

1. 从 TD 仿真设置或导出的功能仿真 .do 中确认工作库与路径基准。含 IP 时先准备相应模型，将本器件系列的仿真模型按工具要求编译并映射。
2. 按依赖顺序编译、展开 testbench 并运行到约定条件。原语未绑定先查库；时间推进后才出现 X 或数值失配，再查激励、复位、有效拍及数据加载。
3. 保留实际执行命令、顶层、首个错误时间/期望/实测值或自检终止行；修正后使用相同刺激复跑。

## 判断失败发生在哪个仿真阶段

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 编译 | 按 TD 选中的系列建立器件模型库，核对本轮的 HDL、生成模型、宏和 include 目录，保留第一条报错。 | 文件找不到时先还原原始工作目录，不把综合后的同名网表混入功能源。 |
| 展开 | 从 transcript 读实际测试根、DUT 实例和原语的逻辑库；缺模块时查模型被编入哪一库及该库映射。 | 所有文件编译成功但仍未绑定，停在展开，不进入数据比较。 |
| 运行 | 在复位释放、输入有效、输出有效处各取一个有意义的拍，保存第一处期望/实测差异。 | 没有结束标志时区分超时、测试根选错与测试台无自检；正常退出本身不能证明功能。 |

### 选择能判定功能的观测点

先确认仿真日志绑定了本次 IPC 所生成的模型。给模型一次确定的读使能，记录发起沿、首个有效输出和撤销使能后的值；若存储器全为未知，单独检查初始化文件的解析目录。

## 执行入口

- [run_simulation.py](scripts/run_simulation.py)：用 Icarus 按给定源顺序编译并运行自检台，核对退出状态和测试指定的整行终止标记。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/run_simulation.py --top <测试顶层> --pass-line "<完整终止行>" <设计源> <测试台>
```

## 验收与停止条件

运行正常退出且完成当前测试约定的全部检查才报告通过；仅有波形时列出观察项。

## 本技能示例

用 `$readable-verilog-td-simulate-rtl 复现当前 .al 工程中首笔读回不符的问题，使用当前 IP 模型和测试顶层，给出第一处失配的采样沿。` 调用。具体输入、正反例和复现命令见[仿真命令、通过用例与首错复现](examples/workflows.md)。

## 官方文档依据

- [安路技术 FAQ：器件模型与功能仿真](https://tech.anlogic.com/Cn/Index/index/p/2/cate/32/cates/44.html)
- [SWUG107 工程仿真指南入口](https://www.anlogic.com/Cn/Index/search/wd/SWUG107)
