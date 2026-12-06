# 高云 Gowin EDA · 参数读回、生成和接口验证

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 厂商工具入口

- 示例修改已有 `sample_rom` 的初始化数据。在当前工程打开 IP 属性，确认支持 `CONFIG.Memory_Initialization_File`。将自带的[初始化文件](words.mi)复制到工程目录，核对 8 位宽及四个地址。把[单核配置脚本](../scripts/configure_rom.tcl)复制到工程目录，在已打开工程的 Tcl 控制台执行：

```tcl
set rom_instance sample_rom
set rom_init words.mi
source configure_rom.tcl
```

- 核对脚本输出的写前与写后属性、实际生成的目标和端口；重新打开保存的工程再读回初始化路径。对象或属性不受支持时保留工具诊断并停止。

SUG1220 的 IP 生成流程说明了 `create_ipc`、`read_ipc`、属性读写及 `generate_target`；设置前先确认当前实例支持相应属性。[SUG1220 Tcl 命令指南：IP 生成流程](https://cdn.gowinsemi.com.cn/SUG1220.pdf#page=79)

## 案例：更换初始化文件，生成后却读回旧数据

用两个内容不同的非零地址作为哨兵，分别记录修改前后的值。先看 report_property 的实际对象数和初始化路径，再检查 generate_target 后本次生成的模型及仿真工作目录。

在目标工程的 Tcl 控制台选择待核对实例（示例名为 sample_rom）：

```tcl
set rom [get_ips sample_rom]
report_property $rom
```

- **判断与复验**　例如请求把地址 1 改为 A5，实际仍为旧值：若生成属性未变，问题在实例/属性；属性已变但模型时间戳和生成日志未变，先重查生成；模型正确但仿真仍旧，检查加载的同名库。
- **交付证据**　最终交付包含属性读回、包装模块名、两处数据值与采样拍。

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

## 区分 IP 配置、生成模型与仿真库

UART 等 IP 的交付有时同时包含 `.ipc`、生成的 `.vo`、器件原语模型 `prim_sim.v` 和专用 testbench。重开 `.ipc` 核对参数后，查看该次生成目录下的仿真脚本；模型的顶层名、形式端口和宏定义必须与当前实例对应。

## 在工程中修改一个实例的多项属性

从工程副本打开 IP，先调用 `list_property` 与该实例的配置指南核对属性名和合法取值。以下 Tcl 变量取自当前任务，不约定核种类。脚本应从本技能目录按实际路径加载。

```tcl
source scripts/configure_instance.tcl
configure_instance $instance_name $requested_properties
```

`requested_properties` 是调用方填写的 Tcl 字典。对照前后两份 `report_property`，保存并重开工程读回答案；核对新生成的综合文件和要求的仿真模型。负例：在字典中加上当前核不存在的键，应在第一次写属性前报错。如果拒绝的是多个合法属性之间的组合，则检查原生工具日志，在干净副本重试。[通用配置过程](../scripts/configure_instance.tcl)
