# 京微齐力 Fuxi · 规格草案、目标对照与缺项反例

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 顶层名称正确，但板上信号没有变化

以已确认的板卡连接表为输入，把器件、管脚、方向和 I/O 电平一起核对。下面的[教学 AOC](port_check.aoc)使用示意信号与管脚；不能把这组管脚分配用于实际板卡。

```shell
python scripts/check_io_binding.py examples/port_check.aoc --signal sample_valid --device H7P20N0L128-M3H1C7 --pin 2 --direction output --standard 1.8V
python scripts/check_io_binding.py examples/port_check.aoc --signal sample_valid --device H7P20N0L128-M3H1C7 --pin 20 --direction output --standard 1.8V
```

第一条应给出空的 `differences`，第二条报管脚 20 与保存的 2 不同。若信号名匹配却方向不符，应查顶层及 AOC 的 `direction`；若电平不符，回查 bank 电源和板卡原理图。[AOC 核对脚本](../scripts/check_io_binding.py)只检查指定端口的保存约束，不证明 PCB 接线或板上电压。字段对照 `vllogic/USB3.0_CH32H417_H7P20_dev_board` 提交 `d4abce9` 的 `h7p20_uhsif_proj/top.aoc`。

## 从需求形成规格

1. 从原理图和活动工程读回器件、封装、时钟源及 I/O 电平。把硬件依据与用户确认的端口方向、位宽、复位及采样条件分别写入规格。
2. 用[单时钟规格样例](design_spec.json)表达一个上升沿读地址的四字 ROM。期望输出在边沿后更新，两个上升沿之间保持。示例中的 10 ns 只用于该演练；把未确认的板级信息写入 `open_questions`。
3. 在本技能的 `examples` 目录运行[规格核对脚本](../scripts/check_design_spec.py)。第一条仅需 Python，第二条另需 pyslang 与[实际顶层](registered_rom.v)。

```shell
python ../scripts/check_design_spec.py design_spec.json
python ../scripts/check_design_spec.py design_spec.json registered_rom.v
```

验收：两次均应返回 `spec_ok: true`，只有第二次应有 `rtl_checked: true`。把规格内 `q.bits` 改成 7，第二次应列出真实位宽 8 并非零退出。交付规格、端口对照和仍缺少的硬件依据。
