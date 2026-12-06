# 京微齐力 Fuxi · 参数读回、生成和接口验证

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：生成 PLL 的 locked 不等于所有输出域已可使用

从生成包装的端口和实际例化中辨认参考时钟、各输出及锁定信号。在一个 H7P20 工程中，pll_fixed 还例化了 pll_detector，并将一路 PLL 输出反馈给检测逻辑。只检查外层端口会漏掉模型依赖。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath src/pll_fixed.v -Pattern 'clkin0|locked|clkout[01]|pll_detector|PLL_TOP'
```

- **判断与复验**　用实际模型检查参考时钟启动、锁定建立、各输出边沿及用户逻辑复位释放的先后顺序。若 locked 一直未起，先查参考时钟和检测器模型是否绑定，再改用户逻辑。
- **交付证据**　交付配置时同时列出生成包装、被例化的原语和检测模块；每个输出的频率与相位分别验收。

## 核对一个生成实例

- 从目标工程读取器件、已有实例名和配置源。只改请求涉及的参数；生成后重新打开配置，保存参数读回、生成日志和例化模板。
- 从本技能的 `examples` 目录用[端口读取脚本](../scripts/read_ports.py)解析[参考顶层](registered_rom.v)。该命令需 Python 和 pyslang。替换为实际生成的 Verilog 顶层时，按编译顺序提供其所需声明和依赖。

```shell
python ../scripts/read_ports.py --top registered_rom registered_rom.v
iverilog -g2012 -s tb_registered_rom -o rom.vvp registered_rom.v tb_registered_rom.sv
vvp rom.vvp
```

- 预期端口为 `clk/In/1`、`addr/In/2`、`q/Out/8`；若顶层名不存在，读取脚本应非零退出。Icarus 自检预期出现 `ROM_PASS words=4 holds=3`。
- 若实际核配置为同步 ROM，按其格式初始化前四个地址为 3C、A5、00、FF，用包装模块连接真实时钟、使能和地址，再以生成模型和器件库替换演练中的参考 RTL，运行[相同自检台](tb_registered_rom.sv)。若实际核是 PLL 或 FIFO，验收各自的锁定/输出时钟或空满/读写时序；ROM 演练只证明端口提取和数据比较方法。
