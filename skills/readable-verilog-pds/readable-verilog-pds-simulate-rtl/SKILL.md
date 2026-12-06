---
name: readable-verilog-pds-simulate-rtl
description: Use when compiling and running Pango RTL testbenches, binding device or IP simulation libraries, checking a self-test completion marker, or diagnosing the first simulation failure.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · RTL 仿真与结果判定

运行 PDS 设计的 RTL 或 IP 功能仿真，并诊断日志中的首个失败阶段。

## 输入与适用范围

确认设计族、DUT、testbench 顶层、仿真层级、源顺序、头文件和数据文件，并约定完成标志或断言判据。

## 工程操作

1. 纯 RTL 可直接使用编译器/模拟器或本地驱动；含 GTP 或生成 IP 时，按该族模型及 IDF 清单准备依赖。Questa 工程按 compile_simlib 产物建立库映射并在展开时指定逻辑库。
2. 从编译日志检查预处理和缺文件，从展开日志检查实例/原语绑定，再按时标、复位和采样边沿定位运行失配。-I 影响编译，读内存文件的相对路径通常依赖运行目录。
3. 保留最早分歧与实际模拟器命令，在相同顶层、模型和刺激下复验。需要验证厂商模型时，独立行为替身只作为对照。

## 先证明绑定的模型，再解释波形

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 纯 RTL | 从设计根和 testbench 根分别建清单；记录实际解析的 top、宏、时间单位及运行目录。 | 相同文件名不能代替库/实例身份。 |
| GTP 或 IP | 按目标族加载 GTP 功能库；由 IDF 选择综合或仿真所需源。对 Questa 使用编译后库映射，对单模块测试可按模型目录查找。 | 缺底层单元、重复定义或时间尺度错误时停止数据比对。 |
| 完成判定 | 保存首次触发的断言或期望/实测差异；要求 exit 状态及该测试独有的终止标志。若无自检，明确人工核对的是哪一段波形。 | 已展开、已运行、功能通过及带延迟验证使用不同证据。 |

### 选择能判定功能的观测点

用现有测试台先证明编译、展开和运行加载同一实例。若已有 PASS 文本，继续读到进程结束，检查之后是否出现致命错误；对超时或缺少终止行的结果分别记录最后一次有效读写及测试根。

## 执行入口

- [run_simulation.py](scripts/run_simulation.py)：用 Icarus 按给定源顺序编译并运行自检台，核对退出状态和测试指定的整行终止标记。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/run_simulation.py --top <测试顶层> --pass-line "<完整终止行>" <设计源> <测试台>
```

## 验收与停止条件

分别报告编译成功、展开完成、功能判据及超时/缺终止标记。

## 本技能示例

用 `$readable-verilog-pds-simulate-rtl 复现当前 .pds 工程中首笔读回不符的问题，使用当前 IP 模型和测试顶层，给出第一处失配的采样沿。` 调用。具体输入、正反例和复现命令见[仿真命令、通过用例与首错复现](examples/workflows.md)。

## 官方文档依据

- [Logos GTP 用户指南，GTP_LUT2](https://pangomicro.com/en/uploads/41390768_1711095922.pdf#page=65)
- [PDS 官方软件及随附手册入口](https://www.pangomicro.com/resources/software/pds/)
- [Icarus Verilog 命令行选项](https://steveicarus.github.io/iverilog/usage/command_line_flags.html)
