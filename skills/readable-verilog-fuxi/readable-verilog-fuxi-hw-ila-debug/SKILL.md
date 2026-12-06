---
name: readable-verilog-fuxi-hw-ila-debug
description: Capture and diagnose on-chip logic analyzer traces with Hercules Microelectronics Fuxi, checking session identity, trigger position and the actual sample window.
metadata:
  version: "v1.0.0"
---

# 京微齐力 Fuxi · 片上逻辑分析与波形采集

按用户指定的信号与事件取得可解释的一次真实板上捕获，或对已有捕获完成定位。

## 选择入口与准备材料

需要同次实现的 ACF、与设计匹配的 ADF、目标器件和已实现的 LA Core。手动例化和自动 DXC 流程都应在最终工程中只保留有效调试资源。

开始前应能定位：板卡、器件链位置、构建/位流标识、分析核、采样时钟、有序位段、触发事件、触发索引、原始窗口。

## 工程操作

1. 在 Tools → Real Time Debug 连接下载器和器件，加载对应 ADF。按 LA Core 表核对当前核、位宽、深度、ref_clk 和触发模型。

2. 从目标事件选择相等、不等或边沿触发；用 Trigger Pos 留出需要的前置样本，Single 与 Multiple 按生成配置选择。开始等待后才在业务端产生事件。

3. 通过 JTAG 读回 EMB 采样数据。若全静态先看 ref_clk，再看数据是否真的接入 data_in；窗口不全时确认触发前的采样点设置和当前所选核。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 能连设备但核列表为空 | 核对当前映像和调试描述是否同次生成，检查目标链与调试时钟。 | 没有核身份时停止，不能把连接成功记为抓取成功。 |
| 已经 arm，一直没有触发 | 确认时钟在运行，在同一采样域观察触发条件是否真会发生；必要时用即时触发单独建立采集通路对照。 | 即时捕获不等价于原条件命中。 |
| 有数据但目标事务看不全 | 查触发位置、预触发样本、窗口数、位序和采集/触发通道角色。 | 若边沿或完整事务不在有效窗口，保留原始数据并调整后重采。 |

## 证据与验收

提交当前会话和原始波形。ADF 可加载、ACF 能下载与实际捕获到指定业务是不同证据。

[check_capture_window.py](scripts/check_capture_window.py) 用于CSV 采样窗口、触发条件与前后样本核对。将一个原生窗口按采样顺序导出或转录为 CSV。`sample` 是窗口内连续样本号，所选信号按整数、0x 或 0b 表示。记录原工具标出的触发索引；即时触发或人工选中的变化点要另外标注。 若窗口截断、样本跳号或比较值含 X/Z，结论为缺少确定证据。原生工具没有逐拍 CSV 时，保存原波形，另抄录所需窗口；本脚本不连接 JTAG。

## 本技能示例

调用 `$readable-verilog-fuxi-hw-ila-debug 分析 Real Time Debug 的采样窗口，找出 req 上升后 ack 首次有效的样本号，并指出是否缺少触发前的数据。`。从技能目录打开[采集窗口的离线复核](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_capture_window.py examples/capture.csv --signal event --index 2 --value 1 --before 2 --after 2 --edge
python scripts/check_capture_window.py examples/capture.csv --signal event --index 3 --value 1 --before 1 --after 1 --edge
```

第一条应报告触发样本 2、5 个样本和空 issues。第二条的电平仍为 1，但前一样本也是 1，应非零退出并指出缺少上升沿。

## 官方文档依据

[福晞软件用户手册官方入口](https://www.hercules-micro.com/index/index/technology) · [京微齐力 Fuxi 官方产品说明](https://www.hercules-micro.com/index/index/core?id=12)
