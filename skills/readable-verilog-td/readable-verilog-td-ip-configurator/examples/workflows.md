# 安路 TD · 参数读回、生成和接口验证

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 在已保存的 IPC 中区分错宽和错拍

从本技能目录运行下面两条命令。[输入](port_a.ipc)是按 TD `BramConfig` 字段编写的教学片段，只用于读回练习。

```shell
python scripts/check_bram_geometry.py examples/port_a.ipc --device EG4S20BG256 --depth 256 --width 16
python scripts/check_bram_geometry.py examples/port_a.ipc --device EG4S20BG256 --depth 256 --width 32
```

第一条应退出零；第二条应非零并显示 `width` 的请求值 32、保存值 16。若几何匹配而数据晚一拍，读取结果中的 `register`，再核对包装模块是否还有一级寄存。单端口的 `PortAOption` 读回不能代替双口核的 B 口核查。[读回脚本](../scripts/check_bram_geometry.py)

工程对照：`wuhanstudio/picorv32_EG4S20`，提交 `d3b0198`，`RISC_V/al_ip/soc_mem.ipc`。该文件将 `mem_type`、`register_a` 和 `fill_all` 分开记录；填充常量与读取外部初始化文件也要分别核实。

## 可运行示例：核对同步 ROM 的实际接口

- 在目标工程中选 ROM，设置 8 位数据，将地址 0 至 3 初始化为 `3C A5 00 FF`。深度选器件允许且能容纳这四个地址的值；从生成页记录时钟、使能、复位、读延迟和实际地址宽度。生成后重新打开保存的配置并核对读回。
- 先用[端口读取脚本](../scripts/read_ports.py)和[参考模块](registered_rom.v)练习接口提取。进入 `examples` 执行下列命令。真实 IP 请把文件和顶层名替换为该次生成的 wrapper，按编译顺序补齐依赖。

```shell
python ../scripts/read_ports.py --top registered_rom registered_rom.v
```

- 预期三个正式端口为 `clk/In/1`、`addr/In/2`、`q/Out/8`。按 JSON 数组逐行核对方向和宽度；退出 0 表示成功读取正式端口。若生成端口带使能，按核说明接到有效电平；深度更大时把地址高位接零。接口不符时记录具体差异。
- 让名为 `registered_rom` 的薄包装连接真实 IP，再用[自检台](tb_registered_rom.sv)代替人工看波形。仿真只编译该包装、生成模型、所需器件库及自检台。预期 `ROM_PASS words=4 holds=3`；多加一级输出寄存器会在预期读取拍出错。保存参数读回、生成日志、端口表与 transcript。

```shell
iverilog -g2012 -s tb_registered_rom -o rom.vvp registered_rom.v tb_registered_rom.sv
vvp rom.vvp
```

示例命令用纯 RTL 练习自检。换用真实 IP 时把生成模型和依赖库列入该次编译，保留同一组读数和延迟判据。

在 PicoRV32 的 EG4S20 工程中，ROM 的 `.ipc` 将 `depth_a`、`width_a` 与 `MemoryInitialization` 分开保存。先读 `init_file_enable`，再按生成器的解析目录查 `init_file`。目录迁移后应重新生成并读取首尾地址，单看 `.ipc` 内的旧路径不能证明数据已经装入。 可在 `wuhanstudio/picorv32_EG4S20`（`d3b0198`） 的 `RISC_V/al_ip/rom.ipc` 核对。

## 让生成模块进入实际源集

在工程 XML 的设计文件集中找到生成包装模块，核对编译时使用的路径与实例声明。单独编译该包装和功能模型可以发现缺少的原语库；随后用原工程展开上层，核实综合器选中的是同一模块。只读到配置文件还不足以确认该实例参与综合。
