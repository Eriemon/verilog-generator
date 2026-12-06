# 安路 TD · 报告读回、时钟覆盖与负裕量反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：外部 20 ns 时钟与内部 8 ns 时钟混在同一张表

先确认外部时钟是端口还是内部网络。把每行分成对象、时钟名、周期、使用该时钟的捕获寄存器；将两个名字都归为“系统时钟”会掩盖跨域问题。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath RISC_V.sdc -Pattern 'create_clock|create_generated_clock|set_false_path'
```

- **判断与复验**　对只有 hold 例外的域间路径，单独核对 setup 是否仍需分析。若某域报告没有端点，先排查时钟绑定和例外覆盖，再判断裕量。
- **交付证据**　报告逐域列出 covered、violating 或缺证据三种结果，并附支持结论的原生路径行。

## 可运行示例：验证时钟覆盖、setup 和 hold

- [clock.sdc](clock.sdc) 在端口 `clk` 上声明周期 10 ns 的 `sys_clk`。在厂商工程读约束后先核对端口命中数为 1，再从同次布线后报告取最差 setup/hold 裕量及覆盖情况。若是板级 I/O，另核对外部输入输出延迟。
- 在 `examples` 运行 [check_timing_readback.py](../scripts/check_timing_readback.py)。教学数据含一个时钟、setup 为 +0.32 ns、hold 为 +0.08 ns。正式工程应随转录文件交付原始报告、阶段和具体页或表名；缺失项保留为未知。

```shell
python ../scripts/check_timing_readback.py design_spec.json timing-readback.json
```

- 预期返回 `timing_fields_match: true`。仅把 hold 改成 −0.08（JSON 中写 `-0.08`），应返回非零并列出 `hold_slack_ns`；只将 `unconstrained_endpoints` 改成 1 也应失败。
- 单时钟检查要求所有字段都有有效读数。多时钟工程另列各工作角、时钟域、域间路径及例外命中；缺报告时保留未验证状态。修订 SDC 后重跑相同阶段，对照前后覆盖数、路径端点与两种裕量。

同一份工程 SDC 可以用 `get_ports` 选外部参考时钟，用 `get_nets` 选内部网络。核对每条约束的对象类别和来源，尤其要复查 `set_false_path` 两端；把另一个设计中的内部时钟名或例外原样移植，可能遗漏真正需要计时的路径。 可在 `wuhanstudio/picorv32_EG4S20`（`d3b0198`） 的 `RISC_V/RISC_V.sdc` 核对。

## 读实现阶段的时序摘要

在本轮物理实现报告中分别读取 Setup/Max 与 Hold/Min 行，记录每行的时钟、WNS、TNS 和违例端点数。若主时钟是 50 MHz，预期周期为 20 ns；不要把保持检查行的零周期关系当作主时钟定义丢失。再核对报告是否列出了应分析的其他时钟域。
