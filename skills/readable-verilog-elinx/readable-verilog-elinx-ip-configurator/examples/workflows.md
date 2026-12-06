# 中科亿海微 eLinx · 参数读回、生成和接口验证

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：ROM 首字正确，最后一段数据错误

对于由多个存储原语组成的实例，按 VQM 中每个 init_file 引用逐一打开对应 MIF。先读 WIDTH、DEPTH、地址进制和数据进制，再把相同逻辑地址映射到实际实例的字和位段。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath design.vqm -Pattern '\binit_file\b' -Context 1,1
```

- **判断与复验**　在每个分块边界两侧各选一字，记录期望值与展开后的值。第一块正确而相邻块错位时，查地址切分与图像分配；整块均为默认值时，查该实例初始化文件能否从运行目录打开。
- **交付证据**　以完整地址范围的逐字比较验收初始化，端口读延迟另由模型验证。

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

## 追踪 RAM 初始化的地址与数据

在使用 VQM 作为综合交付的存储设计中，从入综合的初始化文件追到原语实例，再读取网表中 `init_file` 实际指向的 MIF。比较时先解读地址和数据的进制，逐地址核对有效深度与位宽。全量映射及首个差异地址，比比较 HEX 和 MIF 两个文件的字节摘要更能说明初始化是否保留。
