---
name: readable-verilog-gowin-hw-vio-debug
description: Read and drive supported probes in Gowin Virtual Input Output. Check GVIO instance identity, direction, design-side feedback and the restored value.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · 板上虚拟探针读写

明确读与写的对象、方向、作用时刻及其在真实设计中的可观察结果。

## 选择入口与准备材料

设备已包含 Gowin Virtual Input Output 核；取得实例名、Probe In/Out、宽度、用户时钟和输出同步设置。明确观察请求还是允许改变输出。

开始前应能定位：目标器件、映像、核、探针方向与宽度、允许驱动值、已知基准值、独立反馈节点和观察时刻。

## 工程操作

1. 用 FPGA 逻辑视角区分 GVIO 的输入采样与输出驱动。连接后先读取当前数值，确认选择的核、数值进制、刷新频率与被测逻辑复位状态。

2. 需要写入时指定原值、目标值及设计侧可独立观测的反馈，再通过 GVIO 的启动/发送与刷新入口观察；周期刷新不代表在用户时钟域同一拍采到。

3. 读回寄存设置相同而反馈不变时，先查同步选择、时钟及逻辑是否接受；不要自行扩大写入位段。测试结束读回原值恢复结果。

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 读数始终相同 | 用一个应随业务变化的观察点核实采样时钟、刷新方式和位序。 | 无法建立新读数时只报告通信状态。 |
| 写回一致、逻辑状态不变 | 将控制寄存器的回显与用户时钟域中的接受/反馈信号区分，核查使能和复位。 | 没有独立反馈时，结论限于写配置。 |
| 写后短暂生效或不能恢复 | 检查反馈时刻和设计自身驱动；记录最后实际值，停止继续试写。 | 恢复动作后另取一次读数，不能把发出的恢复请求当作恢复完成。 |

## 证据与验收

当任务只要求观察 Probe In 时不驱动 Probe Out；复位、时钟或板级使能探针只按用户明确范围操作。

[check_probe_transaction.py](scripts/check_probe_transaction.py) 用于目标探针、写入响应、独立反馈与恢复读回。按同一设备、构建、核及探针标识转录会话，保留原始值、请求值、写回值、独立反馈及恢复值。只读任务直接交付原生读数，不使用写入用例作为通过条件。 教学记录来自假定的普通测试使能。实际输出若会引起复位、停钟、链路断开或不可逆动作，不以此示例自动驱动。

## 本技能示例

调用 `$readable-verilog-gowin-hw-vio-debug 用 GVIO 核对 test_enable 的当前值。对允许写入的测试点执行一次变更，用独立反馈确认响应并记录恢复结果。`。从技能目录打开[核对写入与设计侧反馈](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_probe_transaction.py examples/plan.json examples/observed.json
python scripts/check_probe_transaction.py examples/plan.json examples/no_feedback.json
```

第一条传回空 issues。第二条的设置寄存器已经变为 1，但设计反馈仍为 0，应非零退出并指出反馈差异。

## 官方文档依据

[SUG1189 GVIO 操作与刷新](https://cdn.gowinsemi.com.cn/SUG1189E.pdf)
