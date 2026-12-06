---
name: readable-verilog-pds-netlist-debug-insert
description: Use when inserting Pango debug probes into a synthesized netlist, resolving probe bits and their sampling clock, generating a FIC, or verifying that device mapping inserted the debug core.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · 网表调试探针配置与验证

在 PDS Fabric Inserter 中将调试通道接到综合网表的实际节点，并核实插入结果。

## 输入与适用范围

取得当前工程、器件与顶层、综合 ADF/VM、所需信号与位段、采样域、深度及授权终点。已有 FIC 时先判断对应哪次综合网表。

## 工程操作

1. 在 Fabric Inserter 打开当前 ADF，用 ins_list_nets 查询可接网络并记录时钟、层次与位序。对于可从顶层 I/O 缓冲和驱动寄存器唯一解析的端口，也可使用本技能的受限自动化。
2. 根据角色分配采样及触发通道，用 ins_set_net 连接后保存 FIC，重开核对 unit、时钟、深度与每个位索引。无法唯一定位或跨域时停止该通道。
3. 要求实现时将 FIC 用 add_fic 注册到实际构建流程，重新编译及 dev_map；检查插核动作、原生错误、映射数据库和资源开销。

## 从真实寄存器到 FIC 通道再到 Device Map

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 确定可接网 | 打开本轮 ADF/VM 并核对目标顶层，区分输出缓冲器引脚名和寄存器输出实际网名；检查每个网的驱动及采样域。 | 目标被优化、不同域或多义时返回候选和原因，不猜信号。 |
| 生成映射 | 通过 Fabric Inserter 的可连接网表按要求分配有序通道；核对 unit、clockChannel、深度、dataEqualsTrigger 与对应位映射。 | 总位数相同但位序或通道角色不同仍是错配。 |
| 实现证据 | 在正确项目流登记 FIC 并检查本轮 dev_map 的插入动作、零错误与非空数据库。比较插核前后 DRM/LUT/寄存器和时序。 | 只读回 FIC 的 matched 不等于 inserted。板上抓取从配套构建继续。 |

### 决定能否从配置进入实现

保存 FIC 后逐项读回目标采样域、触发宽度和分配的数据信号，核对工程已选中这份配置。若后续实现报告缺少预期调试资源，沿工程加载、核插入和实现三个阶段寻找首个断点。

## 执行入口

- [check_fic.py](scripts/check_fic.py)：核对选定 unit 的采样时钟、深度及探针位映射。
- [create_fic.py](scripts/create_fic.py)：在脚本支持的顶层缓冲/寄存器拓扑下解析现存端口；可选使用线性综合 Tcl 在新工程中核验 device map。任意内部网使用原生 Inserter。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_fic.py <配置.fic> --unit <编号> --clock <时钟网> --depth <点数> --probe <端口号.位号=网名>
```

## 验收与停止条件

区分 inspected、matched 和已完成插入映射。只有库和网表一致且实际板上取得波形，才能报告采样结果。

## 本技能示例

用 `$readable-verilog-pds-netlist-debug-insert 为当前 .pds 工程中的请求信号建立 Fabric Debugger 调试配置，确认采样时钟、触发位序及本轮实现接受的探针。` 调用。具体输入、正反例和复现命令见[实际探针配置与不匹配反例](examples/workflows.md)。

## 官方文档依据

- [Logos GTP 用户指南，第 6 章 GTP_OUTBUF 端口表](https://pangomicro.com/en/uploads/41390768_1711095922.pdf#page=165)
- [PDS 官方软件及随附手册入口](https://www.pangomicro.com/resources/software/pds/)
