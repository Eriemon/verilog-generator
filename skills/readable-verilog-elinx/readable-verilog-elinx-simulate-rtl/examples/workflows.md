# 中科亿海微 eLinx · 仿真命令、通过用例与首错复现

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 同一日志中出现 PASS，当前用例仍可能未完成

AFDX 工程对简短交付用例使用 `[SHORT-TB]` 标签，对另一测试台使用不同标签。编译日志、模拟器退出码及目标测试台的结束行分别保留。下例的[教学 transcript](short_run.txt)包含进度与终止消息，示范如何拒绝用错的测试标签。

```shell
python scripts/check_simulation_marker.py examples/short_run.txt --tag SHORT-TB --returncode 0
python scripts/check_simulation_marker.py examples/short_run.txt --tag MISSING-TB --returncode 0
python scripts/check_simulation_marker.py examples/short_run.txt --tag SHORT-TB --returncode 1
```

预期依次为 `passed`、`missing_marker`、`failed`。相同标签出现两次 PASS 会报告 `ambiguous_run`，提示检查是否拼接了旧日志。真实工程传本次模拟器的实际退出码，而非索引或过滤日志命令的退出码。[终止标记脚本](../scripts/check_simulation_marker.py)

工程对照：`gcmsheng-hub/AFDX-End-System` 提交 `3ebd2e4` 的 `scripts/run_psynth_ms.sh` 和 `tb/tb_delivery_short.v`。

## 可运行示例：检查四次读取和三次保持

- 使用本技能携带的 RTL、testbench 和 [simulate.do](simulate.do)，在工作副本内的 `examples` 目录运行。DUT 顶层是 `registered_rom`，仿真顶层是 `tb_registered_rom`。[Icarus 自检脚本](../scripts/run_simulation.py)和 ModelSim 入口如下，按目标选择一个执行。

```shell
python ../scripts/run_simulation.py --top tb_registered_rom --pass-line "ROM_PASS words=4 holds=3" registered_rom.v tb_registered_rom.sv
```

```shell
vsim -c -do simulate.do
```

- 运行时下降沿改变地址，上升沿后检查数据。只有四次读数与三次保持检查全部完成，才会出现终止行 `ROM_PASS words=4 holds=3`。Icarus 入口还要求编译、运行均返回零且终止标记整行匹配；ModelSim 核对退出状态及本轮 transcript。
- 失败演练：仅改工作副本，把地址 1 的常量 `A5` 改为 `A4`。预期首错为地址 1、期望 A5、实测 A4；保留 transcript 和该次输入。若只见找不到模型或停止于超时，分别记录“展开失败”或“运行未完成”。

AFDX 工程的一个门级仿真变体先编译 `220model.v`、`elinx_mf.v` 和 `elinx_atoms.v`，再编译该次综合的 VQM，最后编译所选 testbench。它把库、网表、测试台及运行日志分别保存，并按该用例标签识别 PASS。复用时以当前器件的库清单替换这些示例文件。 可在 `gcmsheng-hub/AFDX-End-System`（`3ebd2e4`） 的 `sim/psynth_bypass/run_psynth_variant.sh` 核对。

## 分辨综合网表原语与测试激励的错误

RTL 通过而综合网表在复位后出现 X 时，核对原语模型的初始化默认值、IP 复位等待时间及模拟器时间单位。保存厂商原始网表；若要验证模型差异，使用独立的仿真副本。分别保存编译和运行 transcript，要求退出码为零且目标用例输出自己的终止标记。
