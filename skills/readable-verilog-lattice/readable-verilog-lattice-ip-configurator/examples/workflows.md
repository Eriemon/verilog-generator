# Lattice · 参数读回、生成和接口验证

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：一个 IP 目录里同时出现工作设计和评估板约束

Radiant 先从当前 RDF 的 IPX_Module 记录找实例，再区分项目级 PDC 与 IP 下 eval 目录的板卡变体。不要为了消除缺文件消息把全部评估约束加入当前工程。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
[xml]$p = Get-Content -Raw -LiteralPath design.rdf
$p.RadiantProject.Implementation | ForEach-Object { $_.title; $_.Source | Where-Object type -eq 'IPX_Module' | Select-Object name }
```

- **判断与复验**　Diamond 先由 IPexpress 的活动实例追到生成实体、仿真模型和选用的 implementation；iCEcube2 先依其生成器确认目标器件及 PLL 或 RAM 配置。将三者输出按实际顶层端口与参数核对，不能按目录名称互换。
- **交付证据**　若模拟器能绑定而实现失败，分别列出模型源、用于综合的输入和物理约束三份清单。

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
