# 高云 Gowin EDA · 仿真命令、通过用例与首错复现

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：能展开 UART，但 testbench 没检查被测输出

把编译顺序（原语库、生成模型、测试台）、vsim 加载的顶层和本轮运行日志列成三行。公开 UART 例程的逻辑库名 work 并不能说明其下哪个测试模块被选中。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath cmd.do -Pattern '^\s*(vlib|vmap|vlog|vsim|run)\b'
```

- **判断与复验**　若模拟器正常退出但终止标记缺失，检查激励是否等待了一个从未发生的事件。再用一个已知帧核对起始位、停止位和接收有效拍；不要把打开波形窗口当作功能通过。
- **交付证据**　返回最早未满足的条件及其时间戳，若用例从未运行则只交付编译/展开结果。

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

## 从 IP 的仿真目录启动 ModelSim

若 IP 提供 `sim/Modelsim/cmd.do`，先在该目录核对脚本的相对路径。典型次序是建立 work 库、编译 `prim_sim.v`、编译生成的 `.vo`、编译 testbench，再加载测试顶层。遇到原语未绑定时查第一步库加载；遇到端口不符时先查生成模型与当前配置是否配套。
