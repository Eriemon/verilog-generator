# Lattice · 实际探针配置与不匹配反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：RTL 中的 8 位总线，在 EDIF 里只能选到 6 位

Diamond EDIF 流程按实际网表中的独立位追踪被优化、常量折叠或重命名的两位。Radiant Post-Synthesis 先核对当前综合器的保留标记及重生成的网表，再选同域的实际节点。

在本技能目录运行此例：

```shell
python scripts/check_probe_readback.py examples/probe-plan.json examples/probe-readback.json
```

- **判断与复验**　若深度与时钟匹配但位图缺失，先记录两位缺口，不自动用另一总线的同序号补齐。比较插入前后映射资源和时序；iCEcube2 目标在尚无对应插入入口时停在信号识别。
- **交付证据**　在结果中分别给出计划位段、实际选中节点和已用哪次实现确认。

## 演练：分别核对采集与触发字段

从本技能的 `examples` 运行：

```shell
python ../scripts/check_probe_readback.py probe-plan.json probe-readback.json
```

[计划](probe-plan.json)要求在 `clk` 域采集 8 位 q、以 addr 匹配触发、深度为 128 点。至少需要 1024 个数据位，实际存储块数按目标实现读回。[教学读回](probe-readback.json)是标准化转录示例，真实任务另存 Reveal 配置、网表节点名和资源报告。

[核对脚本](../scripts/check_probe_readback.py)应返回 `probe_fields_match: true`；令采集宽度变为 7 或触发条件不同，应报告差异并非零退出。记录配置保存、带核实现和触发捕获分别完成到哪一步。
