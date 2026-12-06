# Microchip Libero SoC · 参数读回、生成和接口验证

以下是可选演练。命令按各节注明的目录执行；写作 `python scripts/…` 的命令从本技能根目录执行，写作 `python ../scripts/…` 的从 `examples` 执行。工程日志、目标器件、示例参数和终止行只适用于对应的用例。

## 案例：Catalog 中有同名 core，父实例仍使用旧配置

从 SmartDesign 父实例记录完整 VLNV、组件实例名与生成的上层实体，再展开配置字段。若实例名相同但 VLNV 或生成配置不同，应先确定要保留哪一个目标配置。

从工程或相应产物所在目录做只读检查，文件名按实际工程替换：

```powershell
Select-String -LiteralPath component.tcl -Pattern 'create_and_configure_core|vlnv|component_name|generate_component' -Context 0,1
```

- **判断与复验**　重新生成组件后，先读正式端口，再查 SmartDesign 的连接及未接管脚；最后确认生成的 HDL 与仿真文件清单均来自当前组件。某个参数变化若不影响端口，应直接读参数和行为，不能只靠端口表判断。
- **交付证据**　保存原配置、单项变更、重新生成后的读回，以及功能模型验收。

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

## 脚本化生成新组件

打开正确器件和设计根的 Libero 工程副本。将原工程导出 Tcl 中的 VLNV、新组件名和参数列表分别赋给下列变量；参数列表元素为 `NAME:VALUE`。仅对新组件使用这个过程。

```tcl
source scripts/generate_catalog_core.tcl
generate_catalog_core $catalog_vlnv $new_component $parameter_list
```

若输入列表中有一项没有属性名与冒号，脚本应在原生创建前拒绝。成功返回后检查 Catalog 配置、生成包装和父 SmartDesign 实际连接，最后重新生成上层并核对本轮层次。[单组件 Tcl 入口](../scripts/generate_catalog_core.tcl)
