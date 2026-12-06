---
name: readable-verilog-td-hw-ila-debug
description: Arm ChipWatcher on an Anlogic target and inspect a clocked capture. Match the BIT and debug description, verify the trigger sample and diagnose incomplete windows.
metadata:
  version: "v1.0.0"
---

# 安路 TD · 片上逻辑分析与波形采集

按用户指定的信号与事件取得可解释的一次真实板上捕获，或对已有捕获完成定位。

## 选择入口与准备材料

ChipWatcher 工程已有可用采样核，手头有 .cwc 和与本轮实现配套的 .bit/.bid。请求可以是一次采集，也可以只分析导出的波形。

开始前应能定位：板卡、器件链位置、构建/位流标识、分析核、采样时钟、有序位段、触发事件、触发索引、原始窗口。

## 工程操作

1. 从 TD 调试入口打开 ChipWatcher，确认 JTAG 链上目标器件，再读启用的 instance、采样时钟与边沿。将配置中的 bit_file、bid_file 追到这次实现；曾经同名的波形不可直接复用。

2. 选择已实现的采集位和触发源，设比较条件、采样深度、触发位置。先配好触发再使目标事务发生；采样时钟在等待期必须继续运行。

3. 采集完成后同时保留触发前后窗口、位序和原生波形。若始终等待，先看时钟及触发网是否可达；若触发但看不到数据，核对采集使能与触发角色。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 能连设备但核列表为空 | 核对当前映像和调试描述是否同次生成，检查目标链与调试时钟。 | 没有核身份时停止，不能把连接成功记为抓取成功。 |
| 已经 arm，一直没有触发 | 确认时钟在运行，在同一采样域观察触发条件是否真会发生；必要时用即时触发单独建立采集通路对照。 | 即时捕获不等价于原条件命中。 |
| 有数据但目标事务看不全 | 查触发位置、预触发样本、窗口数、位序和采集/触发通道角色。 | 若边沿或完整事务不在有效窗口，保留原始数据并调整后重采。 |

## 证据与验收

CWC 中的历史 sample_num 不代表本次抓取成功。更新探针或深度则回到插核与实现；已有匹配映像时可以只做采集。

[check_capture_window.py](scripts/check_capture_window.py) 用于CSV 采样窗口、触发条件与前后样本核对。将一个原生窗口按采样顺序导出或转录为 CSV。`sample` 是窗口内连续样本号，所选信号按整数、0x 或 0b 表示。记录原工具标出的触发索引；即时触发或人工选中的变化点要另外标注。 若窗口截断、样本跳号或比较值含 X/Z，结论为缺少确定证据。原生工具没有逐拍 CSV 时，保存原波形，另抄录所需窗口；本脚本不连接 JTAG。

## 本技能示例

调用 `$readable-verilog-td-hw-ila-debug 分析 ChipWatcher 的采样窗口，找出 req 上升后 ack 首次有效的样本号，并指出是否缺少触发前的数据。`。从技能目录打开[采集窗口的离线复核](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_capture_window.py examples/capture.csv --signal event --index 2 --value 1 --before 2 --after 2 --edge
python scripts/check_capture_window.py examples/capture.csv --signal event --index 3 --value 1 --before 1 --after 1 --edge
```

第一条应报告触发样本 2、5 个样本和空 issues。第二条的电平仍为 1，但前一样本也是 1，应非零退出并指出缺少上升沿。

## 官方文档依据

[安路 ChipWatcher 在线调试教程](https://www.anlogic.com/news/company-news/44.html) · [安路技术 FAQ：器件、编译与在线调试](https://tech.anlogic.com/Cn/Index/index/p/2/cate/32/cates/44.html)
