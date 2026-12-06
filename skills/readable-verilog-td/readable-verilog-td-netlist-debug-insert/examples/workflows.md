# 安路 TD · 实际探针配置与不匹配反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：深度正确但查看的是旧采集

选择当前启用的 ChipWatcher instance 后，将 config 中的深度与本轮采样时钟及边沿一起抄下。若两次构建同名，继续核对 CWC 的 bit_file 和 bid_file 实际解析到哪一轮。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
[xml]$c = Get-Content -Raw -LiteralPath risc_v.cwc
$c.chipwatcher.instance | Where-Object enabled -eq 'yes' | ForEach-Object { $_.clock; $_.config }
```

- **判断与复验**　例如历史 data 条目和当前配置都可显示 512 点。只要位流、BID、实例或采样时钟有一项不同，就把该波形标成来自其他配置；不要从点数一致推断本轮已采集。
- **交付证据**　重新捕获时保留实际触发事件和一段事件前后数据，说明哪些位作触发、哪些位进入存储。

## 可运行示例：核对探针读回与存储预算

- 需求为在 `clk` 上采集 `q[7:0]` 共 128 点，以 `addr[1:0] == 2` 触发。数据至少需要 1024 位采样存储。真实工程根据综合网表中可选的节点核对优化后的名称和位段，记录实际触发表达式。
- 在 `examples` 运行 [check_probe_readback.py](../scripts/check_probe_readback.py)。输入为[采集计划](probe-plan.json)和[教学读回](probe-readback.json)。后者用同种存储资源计数，示例需要 1 块，插核前剩余 3 块。

```shell
python ../scripts/check_probe_readback.py probe-plan.json probe-readback.json
```

- 预期 `probe_fields_match: true`。将读回中的 `capture.q` 改为 7 位，或把可用块数改成 0，应返回非零并指出字段或资源不足。生成器无法找到一个信号时，保留被拒的原名和原因。
- 使用实际配置时，保存后重新打开工具并回读采样域、触发网络、表达式、位宽、深度和资源。区分配置读回、实现后核实和板上触发三个结果；只有最后一项有实际采集数据时才能交付波形。

检查有多个实例的 `.cwc` 时先锁定启用的 `instance`。有的工程在该节点内用 `clock/@clk_name` 和 `polarity` 表示采样域，用 `config/@sample_depth` 保存配置深度。历史采样记录中的 `sample_num` 是某次采集的点数，应与当前配置分别登记。 可在 `wuhanstudio/picorv32_EG4S20`（`d3b0198`） 的 `RISC_V/risc_v.cwc` 核对。

## 核对 ChipWatcher 配置与对应位流

对 XML 形式的 `.cwc`，先核对根节点的 `chip_name`、`bit_file` 和 `bid_file` 是否指向本轮器件与配套产物。展开采集总线的 `Signal` 成员，按 `capture_enable` 核实有效位，再对照 `Triggers` 下实际引用的信号。仅出现在触发列表的信号不能计入采集数据宽度。

## 读取实际保存的采样单元

从本技能目录执行，输入为[教学 CWC 片段](saved_unit.cwc)。用于实物时以当前 CWC 列出的实例、时钟域和器件替换示例值。

```shell
python scripts/check_chipwatcher_unit.py examples/saved_unit.cwc --unit capture --device EG4S20BG256 --clock clk_io --edge posedge --depth 256
python scripts/check_chipwatcher_unit.py examples/saved_unit.cwc --unit capture --device EG4S20BG256 --clock clk_sys --edge posedge --depth 256
```

第二条只有时钟域错误也应失败。保存文件的 bit_file/bid_file 引用随结果返回；两份文件是否与本轮设计配套另作核对。[原生 CWC 读回](../scripts/check_chipwatcher_unit.py)
