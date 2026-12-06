---
name: readable-verilog-pds-hw-vio-debug
description: Use PDS DVIO through its JTAG Hub to inspect ProbeIn and ProbeOut or exercise an authorized test control. Confirm target selection, independent feedback and restoration.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · 板上虚拟探针读写

明确读与写的对象、方向、作用时刻及其在真实设计中的可观察结果。

## 选择入口与准备材料

先匹配支持 DVIO 的器件、DVIO_Jtag_Hub 和目标 DVIO 实例，确认输入/输出探针数、位宽、时钟与已加载工程。

开始前应能定位：目标器件、映像、核、探针方向与宽度、允许驱动值、已知基准值、独立反馈节点和观察时刻。

## 工程操作

1. 依 UG062007 核对 probe_in 和 probe_out 的方向与初始设置。打开 Fabric Debugger 择定对应设备和 DVIO 核，先读现值，核实读数符合当前设计状态。

2. 对允许驱动的普通控制位记录原始值、预期响应和独立反馈。写入后在同一域或同步后的节点观察；若响应跨域，应说明读回时间与设计接受动作的区别。

3. 核数/端口数不符时重新核对本轮 Hub 连接和映像，不使用错误单元的输出。若测试会切换复位或停用外设，先确认操作范围并提供基准恢复步骤。

## 原生入口操作示例

从已连接会话枚举器件和 DVIO，使用本轮显示的两个索引读取目标。`read_dvio` 顺序刷新输入与输出视图。ProbeOut 显示的是驱动设定，响应须在独立 ProbeIn 或下游采样上读回。 [read_dvio.tcl](scripts/read_dvio.tcl)

## 按观测结果处理

| 现场观测 | 要核对的分歧 | 进入下一步的条件 |
|---|---|---|
| 读数始终相同 | 用一个应随业务变化的观察点核实采样时钟、刷新方式和位序。 | 无法建立新读数时只报告通信状态。 |
| 写回一致、逻辑状态不变 | 将控制寄存器的回显与用户时钟域中的接受/反馈信号区分，核查使能和复位。 | 没有独立反馈时，结论限于写配置。 |
| 写后短暂生效或不能恢复 | 检查反馈时刻和设计自身驱动；记录最后实际值，停止继续试写。 | 恢复动作后另取一次读数，不能把发出的恢复请求当作恢复完成。 |

## 证据与验收

以《DVIO IP User Guide》UG062007、Fabric Debugger 用户手册 DVIO Tcl 部分为依据。交付可追溯的读、写、观察与恢复记录。

[check_probe_transaction.py](scripts/check_probe_transaction.py) 用于目标探针、写入响应、独立反馈与恢复读回。按同一设备、构建、核及探针标识转录会话，保留原始值、请求值、写回值、独立反馈及恢复值。只读任务直接交付原生读数，不使用写入用例作为通过条件。 教学记录来自假定的普通测试使能。实际输出若会引起复位、停钟、链路断开或不可逆动作，不以此示例自动驱动。

## 本技能示例

调用 `$readable-verilog-pds-hw-vio-debug 用 DVIO 核对 test_enable 的当前值。对允许写入的测试点执行一次变更，用独立反馈确认响应并记录恢复结果。`。从技能目录打开[核对写入与设计侧反馈](examples/workflows.md)，其中包含可执行命令、预期结果与反例。

在本技能目录用随附观测数据复核：

```shell
python scripts/check_probe_transaction.py examples/plan.json examples/observed.json
python scripts/check_probe_transaction.py examples/plan.json examples/no_feedback.json
```

第一条传回空 issues。第二条的设置寄存器已经变为 1，但设计反馈仍为 0，应非零退出并指出反馈差异。

## 官方文档依据

[PDS 官方软件与随附用户手册](https://www.pangomicro.com/resources/software/pds/)
