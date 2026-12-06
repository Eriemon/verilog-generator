---
name: readable-verilog-elinx-hw-ila-debug
description: Use Bitprobe in eHiway eLinx to identify the loaded design, configure a sample clock and trigger, capture a window, and distinguish a missed event from an incomplete capture.
metadata:
  version: "v1.0.0"
---

# 中科亿海微 eLinx · 片上逻辑分析与波形采集

按用户指定的信号与事件取得可解释的一次真实板上捕获，或对已有捕获完成定位。

## 选择入口与准备材料

官方确认 eLinx 集成 Bitprobe 在线逻辑分析。取得当前工程随附手册、具体器件、已实现的观测信号、下载记录和可运行的采样时钟。

开始前应能定位：板卡、器件链位置、构建/位流标识、分析核、采样时钟、有序位段、触发事件、触发索引、原始窗口。

## 工程操作

1. 打开该工程配套的 Bitprobe 调试会话，确认器件与当前配置能够相互识别，再从实际可选的网络选择采集位。菜单与脚本接口按安装帮助确认，不借用其他厂商命令。

2. 将一个业务事件拆成触发条件与所需数据：如 valid 与 ready 同时有效时观察数据总线。若核只支持单条件，选可观测条件后在采集窗口中核对另一条件。

3. 准备就绪后发起事务，读回前后样本；若无触发，核对用户时钟与事件是否发生，再缩小到单一已知跳变。只能从界面读取时手工抄录并保留原图和样本索引。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 能连设备但核列表为空 | 核对当前映像和调试描述是否同次生成，检查目标链与调试时钟。 | 没有核身份时停止，不能把连接成功记为抓取成功。 |
| 已经 arm，一直没有触发 | 确认时钟在运行，在同一采样域观察触发条件是否真会发生；必要时用即时触发单独建立采集通路对照。 | 即时捕获不等价于原条件命中。 |
| 有数据但目标事务看不全 | 查触发位置、预触发样本、窗口数、位序和采集/触发通道角色。 | 若边沿或完整事务不在有效窗口，保留原始数据并调整后重采。 |

## 证据与验收

本入口面向已具备 Bitprobe 的设计；缺配套调试配置时报告缺件，不把产品说明推导为综合网表插核命令。

[check_capture_window.py](scripts/check_capture_window.py) 用于CSV 采样窗口、触发条件与前后样本核对。将一个原生窗口按采样顺序导出或转录为 CSV。`sample` 是窗口内连续样本号，所选信号按整数、0x 或 0b 表示。记录原工具标出的触发索引；即时触发或人工选中的变化点要另外标注。 若窗口截断、样本跳号或比较值含 X/Z，结论为缺少确定证据。原生工具没有逐拍 CSV 时，保存原波形，另抄录所需窗口；本脚本不连接 JTAG。

## 本技能示例

调用 `$readable-verilog-elinx-hw-ila-debug 分析 Bitprobe 的采样窗口，找出 req 上升后 ack 首次有效的样本号，并指出是否缺少触发前的数据。`。从技能目录打开[采集窗口的离线复核](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_capture_window.py examples/capture.csv --signal event --index 2 --value 1 --before 2 --after 2 --edge
python scripts/check_capture_window.py examples/capture.csv --signal event --index 3 --value 1 --before 1 --after 1 --edge
```

第一条应报告触发样本 2、5 个样本和空 issues。第二条的电平仍为 1，但前一样本也是 1，应非零退出并指出缺少上升沿。

## 官方文档依据

[eLinx 官方产品与 Bitprobe 功能说明](https://www.ehiway.cn/pro/PMcAtVVDUh.html) · [亿海微产品资料中的 eLinx 说明](https://www.ehiway.cn/uploads_file/20231020/20231020174030_390.pdf#page=10)
