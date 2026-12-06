# 紫光同创 PDS · 仿真命令、通过用例与首错复现

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 安装后验证

从此技能的安装目录打开 PowerShell。需要系统终端可找到 `iverilog` 和 `vvp`。RTL 与自检台均随本技能安装。

```powershell
python scripts/run_simulation.py --top tb_top --pass-line "PASS tb_top: 3 comparisons" examples/rtl/top.v examples/tb/tb_top.sv
```

应返回 `passed` 和 3 次比较的完成标记。

### 失败判定

在同一终端执行：

```powershell
python scripts/run_simulation.py --top tb_top --pass-line "PASS tb_top: 4 comparisons" examples/rtl/top.v examples/tb/tb_top.sv
```

应返回 `no_completion_marker`，同时给出要求的标记和实际输出。

## 脚本调用与判定

在本子技能目录执行以下命令。用户工程在其他目录时，将文件参数换为实际路径。[run_simulation.py](../scripts/run_simulation.py)

```shell
python scripts/run_simulation.py --top tb_top --pass-line "PASS tb_top: 3 comparisons" examples/rtl/top.v examples/tb/tb_top.sv
```

脚本按给出的顺序编译源文件，然后运行本次生成的仿真映像。编译、仿真均正常退出，且日志出现独立的一整行完成标记，才返回 `passed`。出现错误、失败标记或超时即停止；`no_completion_marker` 说明尚无测试完成证据。需要厂商 Verilog 模型时追加 `--model-dir`，需要头文件目录时追加 `-I`。

## 运行随附自检用例

1. 进入[示例 RTL](rtl/top.v)的副本，确保有 `rtl/top.v` 和 [tb/tb_top.sv](tb/tb_top.sv)。选中一种可用模拟器。
2. **Questa / ModelSim**：在系统终端新建工作库并运行批处理。

```shell
vlib work
vlog -sv -work work rtl/top.v tb/tb_top.sv
vsim -c work.tb_top -do "run -all; quit -f"
```

   **Icarus**：在同一目录执行。

```shell
iverilog -g2012 -s tb_top -o tb_top.vvp rtl/top.v tb/tb_top.sv
vvp tb_top.vvp
```

3. 期望结束标记为 `PASS tb_top: 3 comparisons`。首次采样填充流水，此后三次在上升沿后检查输出。出现 `sample … expected … got …` 时按序号回查输入、两级寄存器和采样沿。
4. 对含 PDS IP 的设计，将对应功能模型与逻辑库加入模拟器编译及展开流程，再运行同样的自检。若提供的是既有日志，先区分 `vlog` 编译失败、`vsim` 展开失败或自检失配。

## 为 Questa 准备 GTP 仿真库

在提供 `compile_simlib` 的 PDS 控制台中执行。先将 `simulator_bin` 设为包含 Questa 可执行程序的目录；以下示例的设计族为 Logos，仿真库输出到当前目录的 `simlibs`。

```tcl
compile_simlib -Simulator {QuestaSim Simulator} -family {Logos} -language {Verilog} -library {ALL} -simulator_exec_path $simulator_bin -directory [file normalize simlibs]
```

按编译输出的逻辑库名和物理子目录执行 `vmap <逻辑库名> <物理库目录>`，再给 `vsim` 加入对应的 `-L <逻辑库名>`。若原语仍未绑定，检查实际缺失的模块名、器件族和生成 IP 所需依赖。

## 单独验证一个 GTP 原语

1. 查系列手册中的支持器件、端口及参数。以两输入 AND 为例，Logos 查 UG020007 的 GTP_LUT2，Titan3 查 UG070010 的同名条目。输入索引为 `{I1,I0}`，只有索引 3 的输出是 1。
2. 使用随技能安装的[四组输入自检台](tb/lut_tb.v)。

3. 在 PowerShell 中输入包含 `GTP_LUT2.v` 和底层仿真单元的库目录，再运行：

```powershell
$modelDir = Read-Host 'GTP_LUT2.v 所在目录'
iverilog -g2012 -s lut_tb -y $modelDir -o lut.vvp examples/tb/lut_tb.v
if ($LASTEXITCODE -eq 0) { vvp lut.vvp }
```

4. 四组输入全部匹配才应出现 `PASS LUT2: 4 comparisons`。若展开阶段报缺少 UDP，按模型里的实例名补入同一套库的 UDP 文件或其库目录。

## 区分编译路径与运行数据路径

- `+incdir+`（或 `-I`）用于解析编译期的 HDL 头文件。`$readmemh` 或 `$readmemb` 的相对文件名则从仿真运行目录解析。编译通过但 RAM 输出为 X 时，先核对初始化文件、运行目录和数据位宽。
- 对照“行为模型”和“厂商 IP 模型”时，分别建工作库或清空各自的临时库，保持顶层、激励、宏定义与完成标记可追溯。记录实际绑定的模块和模型，避免旧库掩盖缺文件。

## 案例：第一拍为未知，怎样区分流水填充与失配

先核对测试台是否声明了复位行为。本例没有复位，第一次采样只填充第一级。把前三次有效比较按采样沿编号；若从第一沿就拿 q 与同一沿的 d 比，正确的流水也会被判错。

在本技能目录运行此例：

```shell
python scripts/run_simulation.py --top tb_top --pass-line "PASS tb_top: 3 comparisons" examples/rtl/top.v examples/tb/tb_top.sv
```

- **判断与复验**　确认日志中确实有三次比较的终止标记。若是第二个可比边沿开始错，定位该沿之前驱动的 d、第一级寄存器及 q 的更新时刻。若加载的是厂商模型，另查仿真库和实际绑定的模块。
- **交付证据**　报告 DUT、测试根、首次可比拍和结束标记。若观察到未知值，指出其处于允许的填充拍还是有效检查拍。
