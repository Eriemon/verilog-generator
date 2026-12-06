---
name: readable-verilog-libero-hw-ila-debug
description: Capture signals in an instrumented Libero design with Identify Debugger. Match instrumentation, trigger and sample clock, then inspect the captured window or its VCD export.
metadata:
  version: "v1.0.0"
---

# Microchip Libero SoC · 片上逻辑分析与波形采集

按用户指定的信号与事件取得可解释的一次真实板上捕获，或对已有捕获完成定位。

## 选择入口与准备材料

工程已用 Identify 对目标信号进行仪器化，并选用了包含相应调试逻辑的实现。先记录调试根、采样时钟和可追踪的信号。

开始前应能定位：板卡、器件链位置、构建/位流标识、分析核、采样时钟、有序位段、触发事件、触发索引、原始窗口。

## 工程操作

1. 从 Libero Debug Design 的 Identify RTL Debugger 入口连接已编程的目标。确认当前工程、仪器化数据库和设备，核对硬件中的观察组和触发条件。

2. 以可复现的业务事件设置触发，arm 后驱动测试。记录实际捕获深度、触发点及窗口，按时钟样本重建信号。需要更换未仪器化的网时回到设计阶段。

3. 若一直等待，核实采样时钟与触发事件是否同时有效；捕获全零时先看时钟、复位和静态输入。SmartDebug 的 Live Probe/Active Probe 不等同于带历史窗口的 Identify 捕获。

## 按采样时钟读取 VCD

在 Identify Debugger 导出当前采集的 VCD，核对 instrumentation 对应的映像。当 VCD 中含有实际采样时钟时，按完整层次选择该时钟及信号，抽取每个上升沿的稳定值。若导出文件只含离散采样点而无时钟翻转，按原生窗口样本号导出或转录。 [vcd_to_samples.py](scripts/vcd_to_samples.py)

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 能连设备但核列表为空 | 核对当前映像和调试描述是否同次生成，检查目标链与调试时钟。 | 没有核身份时停止，不能把连接成功记为抓取成功。 |
| 已经 arm，一直没有触发 | 确认时钟在运行，在同一采样域观察触发条件是否真会发生；必要时用即时触发单独建立采集通路对照。 | 即时捕获不等价于原条件命中。 |
| 有数据但目标事务看不全 | 查触发位置、预触发样本、窗口数、位序和采集/触发通道角色。 | 若边沿或完整事务不在有效窗口，保留原始数据并调整后重采。 |

## 证据与验收

交付原生会话与实际波形；数字逻辑观测不能替代 SerDes 眼图或引脚外部测量。

[check_capture_window.py](scripts/check_capture_window.py) 用于CSV 采样窗口、触发条件与前后样本核对。将一个原生窗口按采样顺序导出或转录为 CSV。`sample` 是窗口内连续样本号，所选信号按整数、0x 或 0b 表示。记录原工具标出的触发索引；即时触发或人工选中的变化点要另外标注。 若窗口截断、样本跳号或比较值含 X/Z，结论为缺少确定证据。原生工具没有逐拍 CSV 时，保存原波形，另抄录所需窗口；本脚本不连接 JTAG。

## 本技能示例

调用 `$readable-verilog-libero-hw-ila-debug 分析 Identify Debugger 的采样窗口，找出 req 上升后 ack 首次有效的样本号，并指出是否缺少触发前的数据。`。从技能目录打开[采集窗口的离线复核](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_capture_window.py examples/capture.csv --signal event --index 2 --value 1 --before 2 --after 2 --edge
python scripts/check_capture_window.py examples/capture.csv --signal event --index 3 --value 1 --before 1 --after 1 --edge
```

第一条应报告触发样本 2、5 个样本和空 issues。第二条的电平仍为 1，但前一样本也是 1，应非零退出并指出缺少上升沿。

## 官方文档依据

[Identify Debugger 命令参考，write vcd](https://ww1.microchip.com/downloads/aemDocuments/documents/FPGA/swdocs/synopsys/identify_debug_env_reference_2024_2.pdf#page=103)

[Libero Design Flow：Debug Design 与 Identify](https://onlinedocs.microchip.com/oxy/GUID-AFCB5DCC-964F-4BE7-AA46-C756FA87ED7B-en-US-22/GUID-379E48FA-E0B8-467F-9C7B-F8731AB58130.html)
