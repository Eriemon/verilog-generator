---
name: readable-verilog-efinity-hw-ila-debug
description: Use the Efinity Debugger logic analyzer to acquire or review triggered samples and correlate an exported waveform with the selected instance, clock and trigger location.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · 片上逻辑分析与波形采集

按用户指定的信号与事件取得可解释的一次真实板上捕获，或对已有捕获完成定位。

## 选择入口与准备材料

从本轮工程取得 profile 与匹配的编程映像，确认 Debug Wizard 选用的 USER TAP、Logic Analyzer 核名和采样时钟。

开始前应能定位：板卡、器件链位置、构建/位流标识、分析核、采样时钟、有序位段、触发事件、触发索引、原始窗口。

## 工程操作

1. 在 Debugger 的 Profile Editor 导入本次 profile，切回 Debug 视图，选择与设计相同的 USER TAP 并连接设备。若不能发现核，检查映像与 TAP 归属，先不要改比较条件。

2. 按核内探针实际角色配置触发比较及采集窗口。手动和自动插入的多个 profile 可以对应不同 TAP，不能混合其 probe 列表。记录 input pipeline 对观测拍的影响。

3. 启动采样后产生可重复事件，读取波形并核对触发点两侧的数据和时钟。触发有效但数据缺位时回查该位是否配置为可采集。

## 按采样时钟读取 VCD

从 Efinity Debugger 保留触发位置并导出该次采集的 VCD。当 VCD 中含有实际采样时钟时，按完整层次选择该时钟及信号，抽取每个上升沿的稳定值。若导出文件只含离散采样点而无时钟翻转，按原生窗口样本号导出或转录。 [vcd_to_samples.py](scripts/vcd_to_samples.py)

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 能连设备但核列表为空 | 核对当前映像和调试描述是否同次生成，检查目标链与调试时钟。 | 没有核身份时停止，不能把连接成功记为抓取成功。 |
| 已经 arm，一直没有触发 | 确认时钟在运行，在同一采样域观察触发条件是否真会发生；必要时用即时触发单独建立采集通路对照。 | 即时捕获不等价于原条件命中。 |
| 有数据但目标事务看不全 | 查触发位置、预触发样本、窗口数、位序和采集/触发通道角色。 | 若边沿或完整事务不在有效窗口，保留原始数据并调整后重采。 |

## 证据与验收

导出或保存原生会话和波形；资源配置正确而无现场样本时应返回待采集。

[check_capture_window.py](scripts/check_capture_window.py) 用于CSV 采样窗口、触发条件与前后样本核对。将一个原生窗口按采样顺序导出或转录为 CSV。`sample` 是窗口内连续样本号，所选信号按整数、0x 或 0b 表示。记录原工具标出的触发索引；即时触发或人工选中的变化点要另外标注。 若窗口截断、样本跳号或比较值含 X/Z，结论为缺少确定证据。原生工具没有逐拍 CSV 时，保存原波形，另抄录所需窗口；本脚本不连接 JTAG。

## 本技能示例

调用 `$readable-verilog-efinity-hw-ila-debug 分析 Efinity Debugger 的采样窗口，找出 req 上升后 ack 首次有效的样本号，并指出是否缺少触发前的数据。`。从技能目录打开[采集窗口的离线复核](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_capture_window.py examples/capture.csv --signal event --index 2 --value 1 --before 2 --after 2 --edge
python scripts/check_capture_window.py examples/capture.csv --signal event --index 3 --value 1 --before 1 --after 1 --edge
```

第一条应报告触发样本 2、5 个样本和空 issues。第二条的电平仍为 1，但前一样本也是 1，应非零退出并指出缺少上升沿。

## 官方文档依据

[Efinity Debugger Tutorial](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TUTORIALDBG) · [Efinity Software User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE)
