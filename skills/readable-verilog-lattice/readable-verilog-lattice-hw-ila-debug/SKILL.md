---
name: readable-verilog-lattice-hw-ila-debug
description: Acquire or review a triggered trace in Lattice Reveal Analyzer. Match the instrumented build and Reveal project, verify trigger depth, and examine clocked samples.
metadata:
  version: "v1.0.0"
---

# Lattice · 片上逻辑分析与波形采集

按用户指定的信号与事件取得可解释的一次真实板上捕获，或对已有捕获完成定位。

## 选择入口与准备材料

Diamond/Radiant 工程已有匹配的 Reveal 调试实现与目标板；先确认实现、链上设备、采样时钟、触发单元和可存储数据位。

开始前应能定位：板卡、器件链位置、构建/位流标识、分析核、采样时钟、有序位段、触发事件、触发索引、原始窗口。

## 工程操作

1. 打开本轮 Analyzer 工程并连接对应目标。用配置读回核查采样时钟与存储深度；EDIF 下总线可能按位列出，需先确认位序再定义触发比较。

2. 设置触发单元、表达式和位置，arm 后产生用户事务。若使用支持的 Radiant Tcl 命令，可运行 rva_run 等待事件，在数据已回读后用 rva_export_project 的 VCD 选项保存。

3. 保留原始 VCD/会话、采样单位及触发前后窗口。VCD 是变化事件序列，转换为逐拍 CSV 前须按采样时钟重建各位值，不能把每个变化点当成一个时钟周期。

在当前支持这些命令的 Reveal Analyzer Tcl 会话、目标和触发已配置时执行；等待触发可能持续到业务事件发生。仅在有本轮 capture 数据后导出到新文件。

```tcl
rva_run
rva_export_project -vcd $new_capture_file
```

## 按采样时钟读取 VCD

从 Reveal Analyzer 当前采集导出 VCD，保留触发设置与窗口编号。当 VCD 中含有实际采样时钟时，按完整层次选择该时钟及信号，抽取每个上升沿的稳定值。若导出文件只含离散采样点而无时钟翻转，按原生窗口样本号导出或转录。 [vcd_to_samples.py](scripts/vcd_to_samples.py)

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 能连设备但核列表为空 | 核对当前映像和调试描述是否同次生成，检查目标链与调试时钟。 | 没有核身份时停止，不能把连接成功记为抓取成功。 |
| 已经 arm，一直没有触发 | 确认时钟在运行，在同一采样域观察触发条件是否真会发生；必要时用即时触发单独建立采集通路对照。 | 即时捕获不等价于原条件命中。 |
| 有数据但目标事务看不全 | 查触发位置、预触发样本、窗口数、位序和采集/触发通道角色。 | 若边沿或完整事务不在有效窗口，保留原始数据并调整后重采。 |

## 证据与验收

若未触发先验证采样时钟，再查触发单元是否绑定现存网；iCEcube2 工程需另外确认已有采集方案。

[check_capture_window.py](scripts/check_capture_window.py) 用于CSV 采样窗口、触发条件与前后样本核对。将一个原生窗口按采样顺序导出或转录为 CSV。`sample` 是窗口内连续样本号，所选信号按整数、0x 或 0b 表示。记录原工具标出的触发索引；即时触发或人工选中的变化点要另外标注。 若窗口截断、样本跳号或比较值含 X/Z，结论为缺少确定证据。原生工具没有逐拍 CSV 时，保存原波形，另抄录所需窗口；本脚本不连接 JTAG。

## 本技能示例

调用 `$readable-verilog-lattice-hw-ila-debug 分析 Reveal Analyzer 的采样窗口，找出 req 上升后 ack 首次有效的样本号，并指出是否缺少触发前的数据。`。从技能目录打开[采集窗口的离线复核](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_capture_window.py examples/capture.csv --signal event --index 2 --value 1 --before 2 --after 2 --edge
python scripts/check_capture_window.py examples/capture.csv --signal event --index 3 --value 1 --before 1 --after 1 --edge
```

第一条应报告触发样本 2、5 个样本和空 issues。第二条的电平仍为 1，但前一样本也是 1，应非零退出并指出缺少上升沿。

## 官方文档依据

[Radiant Reveal Inserter / Analyzer 用户指南](https://www.latticesemi.com/api/document/download?id=54789) · [Reveal 使用指南：Controller 与调试](https://www.latticesemi.com/api/document/download?id=53770)
