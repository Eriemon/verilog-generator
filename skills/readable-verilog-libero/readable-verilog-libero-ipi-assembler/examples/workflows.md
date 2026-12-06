# Microchip Libero SoC · 检查系统边界、单一驱动及地址窗口

此练习使用教学数据演示判定过程，不依赖其他技能、厂商许可证或连接的板卡。真实工程请保留原生文件和采集条件，对照主入口的厂商步骤取数。

## 输入与运行位置

复制整个技能，在其根目录运行。需要 Python 标准库。把本轮原生系统导出的端点方向、宽度、时钟与复位归属，以及连接和地址窗口转录到 JSON。经宽度转换、CDC 或 reset bridge 时，在模型中写出桥的两侧端口，不能用一个例外开关吞掉不匹配。

- [connected.json](connected.json)
- [overlap.json](overlap.json)

## 正常与失败用例

```shell
python scripts/check_system_connections.py examples/connected.json
python scripts/check_system_connections.py examples/overlap.json
```

第一条应有两条有效连接、两个地址窗口。第二条在同一 master 的地址空间形成重叠并非零退出。也可在工作副本改变 sink 的时钟域验证域错误。

## 原生入口操作示例

在已打开的 SmartDesign 中取设计名、驱动端与受端完整 pin 名。连接端点后用设计检查定位未驱动输入或多驱动，再生成本次组件，复查 HDL 层次与约束。 [connect_design.tcl](../scripts/connect_design.tcl)

```tcl
source scripts/connect_design.tcl
connect_design_pins $design $source $sink
# 完成其余连线并通过 SmartDesign 检查后生成
generate_connected_design $design
```

## 回到工程中复验

画布保存、DRC 通过、生成 HDL、父设计展开与功能事务属于连续但不同的证据。 原生设计还要针对总线协议、时钟频率、复位极性、中断、未使用端口和顶层展开逐项核对，此核查只覆盖转录的同步接口合同。

[检查器](../scripts/check_system_connections.py)。
