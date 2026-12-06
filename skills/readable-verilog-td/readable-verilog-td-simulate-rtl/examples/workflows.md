# 安路 TD · 仿真命令、通过用例与首错复现

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：地址正确，首字为 X

同一 ROM 做两次读取：地址 0 选确定的初值，地址末尾选另一已知非零字。先在 transcript 搜索初始化文件打开失败，再在波形查首个有效采样沿。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath sim.log -Pattern 'init|cannot open|not found|ROM_FAIL|ROM_PASS' -Context 1,2
```

- **判断与复验**　若所有地址均为零，检查 IPC 的初始化开关及填充值；若读数总是等于上一个地址的数据，核对输出寄存器与自检台读取拍。只改一个条件并用相同激励复跑。
- **交付证据**　交付对照包含实例、地址、采样沿、期望字和实测字，并标明使用了行为 ROM 还是生成的安路模型。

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

## 分开复验叶模块和板级顶层

当一个工程同时有 UART 发送接收自检台和整机自检台时，先用叶模块用例核对位周期、采样沿和复位释放，再用顶层用例核对接线。两次各自指定 testbench 顶层并记录结果，避免把另一个 testbench 的结束标记当成本例通过。
