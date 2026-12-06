---
name: readable-verilog-pds-hw-ila-debug
description: Capture trigger and data channels with PDS Fabric Debugger, identify the active core, arm the acquisition and check trigger placement and pretrigger samples.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · 片上逻辑分析与波形采集

按用户指定的信号与事件取得可解释的一次真实板上捕获，或对已有捕获完成定位。

## 选择入口与准备材料

需要已映射插核且已匹配器件的工程、FIC 与编程映像。检查采样时钟、unit、通道分组和有效位序。

开始前应能定位：板卡、器件链位置、构建/位流标识、分析核、采样时钟、有序位段、触发事件、触发索引、原始窗口。

## 工程操作

1. 在 Fabric Debugger 的器件链中确认当前设备和调试核；可在该环境内调用本技能的只读 Tcl 查看选中核和总线。核和 FIC 对不上时回到实现材料，不要直接套用旧触发方案。

2. 在 Trigger Setup 配置 Trigger Condition、Capture Settings 及窗口。Run 后再让业务发生；Trigger Immediate 忽略常规触发/存储条件，可作为采样通路检查，但不能验收业务条件。

3. 保存 Waveform 与 Listing 中该窗口的样本及位置，必要时查显示进制和总线反转。Waiting for trigger 时先检查采样域与所选条件；读回成功但波形不符时再核对配置的位映射。

在已连接目标的 Fabric Debugger Tcl Console 运行以下只读命令，核名与信号分组匹配后再进入触发设置。

```tcl
dbg_get_cur_core
dbg_get_buses
```

## 原生入口操作示例

在 Fabric Debugger 已连接且已选核的 Tcl Console 中加载。先用 `capture_identity` 对照采样总线及触发通道，再用 `capture_arm` 等待设置的条件。仅为测试采样链路时才选 `capture_immediate`，提前结束用 `capture_stop`。保存触发位置、时钟和原始窗口。 [capture_session.tcl](scripts/capture_session.tcl)

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 能连设备但核列表为空 | 核对当前映像和调试描述是否同次生成，检查目标链与调试时钟。 | 没有核身份时停止，不能把连接成功记为抓取成功。 |
| 已经 arm，一直没有触发 | 确认时钟在运行，在同一采样域观察触发条件是否真会发生；必要时用即时触发单独建立采集通路对照。 | 即时捕获不等价于原条件命中。 |
| 有数据但目标事务看不全 | 查触发位置、预触发样本、窗口数、位序和采集/触发通道角色。 | 若边沿或完整事务不在有效窗口，保留原始数据并调整后重采。 |

## 证据与验收

官方安装包 Fabric Debugger 用户手册 §5.3–5.4 及 Tcl 章节为现场操作依据；插核成功、触发到达和捕获内容三项独立。

[check_capture_window.py](scripts/check_capture_window.py) 用于CSV 采样窗口、触发条件与前后样本核对。将一个原生窗口按采样顺序导出或转录为 CSV。`sample` 是窗口内连续样本号，所选信号按整数、0x 或 0b 表示。记录原工具标出的触发索引；即时触发或人工选中的变化点要另外标注。 若窗口截断、样本跳号或比较值含 X/Z，结论为缺少确定证据。原生工具没有逐拍 CSV 时，保存原波形，另抄录所需窗口；本脚本不连接 JTAG。

## 本技能示例

调用 `$readable-verilog-pds-hw-ila-debug 分析 Fabric Debugger 的采样窗口，找出 req 上升后 ack 首次有效的样本号，并指出是否缺少触发前的数据。`。从技能目录打开[采集窗口的离线复核](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_capture_window.py examples/capture.csv --signal event --index 2 --value 1 --before 2 --after 2 --edge
python scripts/check_capture_window.py examples/capture.csv --signal event --index 3 --value 1 --before 1 --after 1 --edge
```

第一条应报告触发样本 2、5 个样本和空 issues。第二条的电平仍为 1，但前一样本也是 1，应非零退出并指出缺少上升沿。

## 官方文档依据

[PDS 官方软件与随附用户手册](https://www.pangomicro.com/resources/software/pds/)
