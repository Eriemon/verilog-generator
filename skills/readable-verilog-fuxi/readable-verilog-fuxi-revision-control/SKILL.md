---
name: readable-verilog-fuxi-revision-control
description: Reproduce a Fuxi project stage from its HPR, design sources, IP settings, AOC and timing inputs, then compare the new artifacts.
metadata:
  version: "v1.0.0"
---

# 京微齐力 Fuxi · 工程移交与干净重建

按 Fuxi 工程记录恢复设计输入，在独立目录重建并核对指定阶段。

## 输入与适用范围

取得 HPR、目标器件、顶层、分析角及编译目标，确认本次是否需要码流生成或仅需综合。

## 工程操作

1. 从 files/file 按工程目录还原路径，核对 AOC、SDC、IP 配置、生成模块、宏与初始化数据。对工具内生成的输入记录再生步骤；另存不可再生的必要交付物。
2. 在新副本使用原工程已验证的 CLI 或 GUI 阶段操作；记录真实工作目录及综合、实现、码流生成各自的结果。先检查上游产物再交给下游。
3. 对照两次执行的 HPR 器件与顶层、有效约束、资源/时序及请求的输出。ACF 格式转换只消费已有文件，不能证明重建已成功。

## 按 HPR、AOC、SDC 还原同一设计

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 受控入口 | 以 .hpr 定位器件、顶层和活动文件；再补 IP Wizard 的生成输入、间接包含、初始化文件和必要的外部模型。 | 同名 .acf 属于结果，不能代替输入清单。 |
| 工程设置 | 同时恢复时序分析角和与目标阶段相关的构建参数。用 AOC 确认板级电气设置，SDC 确认时钟。 | 同样的 HDL 搭配不同的管脚或时钟目标不能直接比较。 |
| 执行 | 在无旧输出的副本中重放经核实的工程操作，从综合到目标阶段核对日志和生成时间。 | 格式转换从已有 ACF 开始，应与生成 ACF 及写板三个动作分开。 |

### 证明可重建，而不只是可复制

把 HPR 中的源与 IP Wizard 的原始配置、头文件和外部数据一起移交。重新生成 ACF 后，比较此次读入的源、目标设备与运行阶段；同名 ACF 不能独立证明变体和基准相同。

## 执行入口

- [check_project_inputs.py](scripts/check_project_inputs.py)：只读核对 HPR 目标与所列文件是否存在。
- [compare_rebuild.py](scripts/compare_rebuild.py)：从清单读取受控输入和确定性输出，逐项比较两套独立目录的内容。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_project_inputs.py <工程.hpr>
```

## 验收与停止条件

交付输入清单、可复现的阶段顺序和新产物。发现缺件或陈旧输出时记录具体路径和消费阶段。

## 本技能示例

用 `$readable-verilog-fuxi-revision-control 把当前 .hpr 工程移交到新的工程目录，列出必须保留的输入，重建后比对器件、顶层、IP 和约束。` 调用。具体输入、正反例和复现命令见[独立重建及缺件、差异判定](examples/workflows.md)。

## 官方文档依据

- [京微齐力 Fuxi 官方产品说明](https://www.hercules-micro.com/index/index/core?id=12)
- [官方资料下载：Fuxi User Guide](https://www.hercules-micro.com/index/index/technology)
