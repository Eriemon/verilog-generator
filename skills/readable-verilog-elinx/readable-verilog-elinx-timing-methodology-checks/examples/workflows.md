# 中科亿海微 eLinx · 报告读回、时钟覆盖与负裕量反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：交付正确并不表示异步接口也已计时

对照实际工程的时钟清单，为生产和消费数据的两侧各追一个寄存器端点，再确认 SDC 是否把同步域或异步关系描述准确。如果仅有端到端仿真时间，先给出待取的 STA 报告字段。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath design.sdc -Pattern 'create_clock|create_generated_clock|set_clock_groups|set_false_path'
```

- **判断与复验**　例如一次传输花费若干仿真周期，不能据此给出 setup 正裕量。要求同一实现的发起/捕获时钟、路径类型、工作角和最差 slack；缺任一关键项按未验证处理。
- **交付证据**　对修正前后报告使用相同角与路径组，注明覆盖范围是否改变。

## 可运行示例：验证时钟覆盖、setup 和 hold

- [clock.sdc](clock.sdc) 在端口 `clk` 上声明周期 10 ns 的 `sys_clk`。在厂商工程读约束后先核对端口命中数为 1，再从同次布线后报告取最差 setup/hold 裕量及覆盖情况。若是板级 I/O，另核对外部输入输出延迟。
- 在 `examples` 运行 [check_timing_readback.py](../scripts/check_timing_readback.py)。教学数据含一个时钟、setup 为 +0.32 ns、hold 为 +0.08 ns。正式工程应随转录文件交付原始报告、阶段和具体页或表名；缺失项保留为未知。

```shell
python ../scripts/check_timing_readback.py design_spec.json timing-readback.json
```

- 预期返回 `timing_fields_match: true`。仅把 hold 改成 −0.08（JSON 中写 `-0.08`），应返回非零并列出 `hold_slack_ns`；只将 `unconstrained_endpoints` 改成 1 也应失败。
- 单时钟检查要求所有字段都有有效读数。多时钟工程另列各工作角、时钟域、域间路径及例外命中；缺报告时保留未验证状态。修订 SDC 后重跑相同阶段，对照前后覆盖数、路径端点与两种裕量。

## 区分功能用例、性能测量与 STA

综合网表自检台返回正确载荷、资源报告列出 LUT/FF、工作负载测得处理时延，是三种不同证据。三者均无法给出布线后寄存器路径的最差 setup/hold。遇到只交付上述结果的工程，明确列出所缺的时钟报告、受约束端点和布局布线阶段。
