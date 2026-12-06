---
name: readable-verilog-gowin-hw-ila-debug
description: Use Gowin Analyzer Oscilloscope to arm a capture, locate a trigger and read an actual sample window. Diagnose missing cores, absent clocks and truncated GAO traces.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · 片上逻辑分析与波形采集

按用户指定的信号与事件取得可解释的一次真实板上捕获，或对已有捕获完成定位。

## 选择入口与准备材料

取得已包含 GAO 的工程、对应的配置文件、码流、目标器件与采样时钟。先区分 .gao 和 .rao 对应的节点阶段。

开始前应能定位：板卡、器件链位置、构建/位流标识、分析核、采样时钟、有序位段、触发事件、触发索引、原始窗口。

## 工程操作

1. 在 GAO 中打开匹配当前码流的配置，选择目标核、采样域和捕获窗口。检查 Trigger Ports 与 Capture Signals 是否均含任务要求的位；触发信号不一定被存储。

2. 按事件条件和窗口数配置触发，开始等待后再发起目标业务。若只是确认采样时钟活动，可使用工具提供的即时捕获，但应另存为时钟/采集通路对照。

3. 从捕获窗口读回触发位置和可见位序，分别检查窗口边界与第一笔完整事务。多窗口不要按连续时钟拼成长序列。

## 按采样时钟读取 VCD

从 GAO 已触发的单个窗口导出 VCD。当 VCD 中含有实际采样时钟时，按完整层次选择该时钟及信号，抽取每个上升沿的稳定值。若导出文件只含离散采样点而无时钟翻转，按原生窗口样本号导出或转录。 [vcd_to_samples.py](scripts/vcd_to_samples.py)

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 能连设备但核列表为空 | 核对当前映像和调试描述是否同次生成，检查目标链与调试时钟。 | 没有核身份时停止，不能把连接成功记为抓取成功。 |
| 已经 arm，一直没有触发 | 确认时钟在运行，在同一采样域观察触发条件是否真会发生；必要时用即时触发单独建立采集通路对照。 | 即时捕获不等价于原条件命中。 |
| 有数据但目标事务看不全 | 查触发位置、预触发样本、窗口数、位序和采集/触发通道角色。 | 若边沿或完整事务不在有效窗口，保留原始数据并调整后重采。 |

## 证据与验收

若 GAO 找不到核，先排查连接的器件、配置种类和含调试逻辑的码流；重复烧录与更改工程均须属于本次任务。

[check_capture_window.py](scripts/check_capture_window.py) 用于CSV 采样窗口、触发条件与前后样本核对。将一个原生窗口按采样顺序导出或转录为 CSV。`sample` 是窗口内连续样本号，所选信号按整数、0x 或 0b 表示。记录原工具标出的触发索引；即时触发或人工选中的变化点要另外标注。 若窗口截断、样本跳号或比较值含 X/Z，结论为缺少确定证据。原生工具没有逐拍 CSV 时，保存原波形，另抄录所需窗口；本脚本不连接 JTAG。

## 本技能示例

调用 `$readable-verilog-gowin-hw-ila-debug 分析 GAO 的采样窗口，找出 req 上升后 ack 首次有效的样本号，并指出是否缺少触发前的数据。`。从技能目录打开[采集窗口的离线复核](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_capture_window.py examples/capture.csv --signal event --index 2 --value 1 --before 2 --after 2 --edge
python scripts/check_capture_window.py examples/capture.csv --signal event --index 3 --value 1 --before 1 --after 1 --edge
```

第一条应报告触发样本 2、5 个样本和空 issues。第二条的电平仍为 1，但前一样本也是 1，应非零退出并指出缺少上升沿。

## 官方文档依据

[SUG114 在线逻辑分析仪](https://cdn.gowinsemi.com.cn/SUG114.pdf)
