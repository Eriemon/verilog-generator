# 高云 Gowin EDA · 实际探针配置与不匹配反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：触发能见，波形中没有相应位

逐项比对 Trigger Ports 和 Capture Signals。一个 UART 分析示例分别使用 serialin、serialout 作为触发源，同时单独把它们放入采集列表；需要在波形中看见输入数据时，两侧配置都要核对。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath rs232.rao -Pattern 'sample_clock=|storage_depth=|window_num=|capture_amount=|capture_enable=|<Trigger '
```

- **判断与复验**　从本次 GAO 配置读回 storage depth、窗口数和触发位置。把总存储量与每次捕获窗口的样本数分列，不要把 RTL 配置 .rao 的节点直接传给综合网表配置 .gao。
- **交付证据**　若目标网络被优化，记录不可选的位段及其实际驱动寄存器，重新选择后再核查资源预算。

## 可运行示例：核对探针读回与存储预算

- 需求为在 `clk` 上采集 `q[7:0]` 共 128 点，以 `addr[1:0] == 2` 触发。数据至少需要 1024 位采样存储。真实工程根据综合网表中可选的节点核对优化后的名称和位段，记录实际触发表达式。
- 在 `examples` 运行 [check_probe_readback.py](../scripts/check_probe_readback.py)。输入为[采集计划](probe-plan.json)和[教学读回](probe-readback.json)。后者用同种存储资源计数，示例需要 1 块，插核前剩余 3 块。

```shell
python ../scripts/check_probe_readback.py probe-plan.json probe-readback.json
```

- 预期 `probe_fields_match: true`。将读回中的 `capture.q` 改为 7 位，或把可用块数改成 0，应返回非零并指出字段或资源不足。生成器无法找到一个信号时，保留被拒的原名和原因。
- 使用实际配置时，保存后重新打开工具并回读采样域、触发网络、表达式、位宽、深度和资源。区分配置读回、实现后核实和板上触发三个结果；只有最后一项有实际采集数据时才能交付波形。

## 先确认复用的是哪种 GAO 配置

示波器演示工程也可能只带 `.rao`。在打开配置前先看它属于 RTL 还是 Post-Synthesis Netlist。若任务要求综合后插核，从当前综合网表重新核对节点和位段，保存对应的 `.gao`；原 `.rao` 中的名字只用作查找线索。
