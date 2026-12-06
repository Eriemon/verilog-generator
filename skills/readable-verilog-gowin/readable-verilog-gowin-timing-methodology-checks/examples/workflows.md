# 高云 Gowin EDA · 报告读回、时钟覆盖与负裕量反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：反向数据总线缺少 hold 侧预算

从 GPRJ 已启用的 SDC 入手，对一个数据位查参考时钟、输入 min/max、输出 min/max 四项，再沿总线扩展到其余位。Sipeed 的 nano/src/nano.sdc 同时约束读写方向，其中输出最小延迟出现负值。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath nano.sdc -Pattern 'set_(input|output)_delay.*PSRAM_SIO\[0\]'
```

- **判断与复验**　不要把负的约束值误报成负 slack；前者是外部接口预算，后者来自本轮布局布线。若缺失一侧，先核实接口手册和板级延迟，再重跑并比较该方向的端点数与裕量。
- **交付证据**　输出应列明方向、端口位段、参考时钟、预算来源和实现报告位置。

## 可运行示例：验证时钟覆盖、setup 和 hold

- [clock.sdc](clock.sdc) 在端口 `clk` 上声明周期 10 ns 的 `sys_clk`。在厂商工程读约束后先核对端口命中数为 1，再从同次布线后报告取最差 setup/hold 裕量及覆盖情况。若是板级 I/O，另核对外部输入输出延迟。
- 在 `examples` 运行 [check_timing_readback.py](../scripts/check_timing_readback.py)。教学数据含一个时钟、setup 为 +0.32 ns、hold 为 +0.08 ns。正式工程应随转录文件交付原始报告、阶段和具体页或表名；缺失项保留为未知。

```shell
python ../scripts/check_timing_readback.py design_spec.json timing-readback.json
```

- 预期返回 `timing_fields_match: true`。仅把 hold 改成 −0.08（JSON 中写 `-0.08`），应返回非零并列出 `hold_slack_ns`；只将 `unconstrained_endpoints` 改成 1 也应失败。
- 单时钟检查要求所有字段都有有效读数。多时钟工程另列各工作角、时钟域、域间路径及例外命中；缺报告时保留未验证状态。修订 SDC 后重跑相同阶段，对照前后覆盖数、路径端点与两种裕量。

## 沿 PLL 和分频器逐段核对派生时钟

一个 HDMI 工程在输入端口上定义主时钟，把 PLL 输出建为五倍频，再以该输出为源对分频器输出建立五分频时钟。末级频率回到主频也不能省去中间时钟关系。依次检查源端口、PLL 引脚、分频输出引脚是否命中，并与时钟报告中的主从关系对照。
