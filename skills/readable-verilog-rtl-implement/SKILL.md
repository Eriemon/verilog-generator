---
name: readable-verilog-rtl-implement
description: Implement a complete Verilog-2001 module from a confirmed specification, including its ports, datapath, control and cycle timing. Use synthesizable RTL for FPGA or ASIC targets and a behavioral DUT for a simulation-only target.
metadata:
  version: "v1.0.7"
---

# RTL 模块实现

新模块默认由[总调度器](../readable-verilog-generator/SKILL.md)统筹。已收到 rtl-implement 分派或用户明确只要局部 RTL 时，从用户已明确确认的规格及接口开始。新功能缺少本版确认时，先交 spec 向用户展示并等待回复；收到“只要代码”时缩减交付物，仍要确认本次行为。

## 定接口与名称

从已确认的规格识别协议端点。涉及协议端点时读取[总线技能](../readable-verilog-bus/SKILL.md)和对应协议页。RTL、父实例和 TB 使用已确认的完整端口名，共享时钟和厂商固定 formal 沿用接口契约。

实例化时按[排版规则](../readable-verilog-format/SKILL.md)书写。每个具名参数或端口独占一行，按原接口分组和顺序绑定。具名端口连接后写方向、子模块声明的位范围和原用途尾注，保留已有说明，定义不明时不猜。单比特端口、wire、reg 与具名端口尾注显式写位宽。按任务的 code_style 排版，紧凑版用 `[0:0]`，宽松版用 `[1 - 1 : 0]`。紧凑版保留 align_instance_columns 选项。

1. 从规格和父实例确认模块名、参数、端口顺序、方向、signed 属性、位宽表达式、时钟/复位、优先级、接受条件及输出延迟。按域、接口和通道分组。数据、掩码和派生字段共用参数，核对默认配置及另一组合法展开。
2. 按对象保存的量、触发的事件及消费者命名。区分计数值、目标和剩余量，区分请求、接受、忙与完成。保留有协议、速率或通道含义的数字，清除重复前缀、版本尾缀、匿名编号及仅含 tmp、dummy、signal 的主体。

   | 对象 | 约定 |
   |---|---|
   | 模块、文件、实例 | 文件对应模块职责，实例说明父层用途，自检台用 `tb_<被测功能>`。 |
   | 端口 | `i_`、`o_`、`io_` 后接协议/角色和功能。按时钟域和实际接口分组，每组首个端口前写独占一行的区域标题，组间空一行。同一事务的输入和输出归在一起。 |
   | 参数与状态 | 只有模块头 `#(...)` 内的 `parameter` 使用 `C_<功能量>`。模块体内的 `localparam` 和 `parameter` 使用无 `C_` 前缀的大写功能名；表达式中引用的模块头参数保留原名。状态编码用 `ST_<动作或等待条件>`。 |
   | 内部信号 | 按职责选 `reg_`、`cnt_`、`flag_`、`enc_`、`dec_`、`state_`；已有输出代理用 `_o`。去掉标记仍能说明用途，如 `cnt_committed_transactions`。 |
3. 按平台落地。FPGA 专用资源交[FPGA](../readable-verilog-fpga/SKILL.md)核对器件库；ASIC 用工艺宏或可推断逻辑；纯仿真按约定时标建模。绑定厂商 formal 时由[总线](../readable-verilog-bus/SKILL.md)用 `bus-ports --top <顶层> --instance <顶层.实例>` 核对实例参数覆写后的位宽。

遇到生成循环或条件展开时读取[`generate` 展开块](../readable-verilog-generate-block/SKILL.md)；声明或修改子程序时按种类读取[function](../readable-verilog-function/SKILL.md)或[task](../readable-verilog-task/SKILL.md)。

## 落实周期行为

写硬件 RTL 前与[流水化专项](../readable-verilog-pipeline/SKILL.md)同轮装载。先从源寄存器追到下一寄存边界：区分循环的独立复制与逐项累积，展开函数内算术，把动态寻址、选择和结果写回放到同一路径上。按规格的吞吐、允许延迟及资源选并行、分拍或复用。切分时同步延迟数据、valid 和控制；需改变可见拍序先回 spec。纯仿真目标沿用功能契约。

写 RTL 前同轮读取[代码压缩](../readable-verilog-compact/SKILL.md)，逐项处理普通 if/else 链、case 项、循环体和任务调用。多语句分支及用于确定 `else` 归属的块保留 `begin/end`。

- **驱动与选择**：逐位段确定唯一驱动。子模块输出和连续赋值接 net；时钟过程用非阻塞赋值，组合逻辑优先 `always @*` 与阻塞赋值。用默认赋值及分支覆盖目标，有意锁存说明保持条件。按[always 块](../readable-verilog-always/SKILL.md)优先让每个时序块写一个寄存器；多个目标需要共同更新时，按采样关系和实现要求决定是否保留。
- **位宽与算术**：从输入极值推导比较、加减乘及累加的中间位宽、符号和小数点位置。字面量显式定宽定进制；需要进位时先扩展。明确截断、回绕或饱和及可见周期。函数返回值与 task 实参/形参均核对宽度、符号。
- **时钟与复位**：普通使能放在时钟过程内。门控时钟选目标工艺专用资源，避免组合逻辑、计数位生成新时钟。异步复位核对无毛刺来源、有效沿和各域释放。只按规格复位可观察状态，保留显式初值，不给缺省声明补零。CDC 对电平、脉冲和多位事务分别选择同步或握手。
- **状态与参数**：分支用单比特或显式归约/比较，检查 case 标签宽度、重叠、未命中及非法恢复；避免用 X/Z、通配比较或综合指令掩盖未定义路径；真实三态按端口契约处理。按[状态机](../readable-verilog-fsm/SKILL.md)实现三段式，核对复位入口、可达转移、保持和退出。代入最小/最大参数、零/一级深度和非二次幂，验算终值能否表示并到达。确定 generate/循环展开次数与成本；大查表按访问模式选译码、ROM/RAM 或原语。可综合子程序避免递归、隐式全局写入及仿真等待。
- **协议与流水**：每个参数模式说明硬件、载荷字段、输出及延迟。ready/valid 同拍有效才消费整拍；停顿保持 valid、数据和 sideband。定义 flush、复位与新输入同拍的优先级。源不可反压时明确保留/丢弃和中途恢复的事务边界。插流水级前核对背压与可见延迟；一级可换入缓冲例为 `in_ready = !out_valid || out_ready`。硬件延迟按周期实现，纯仿真 DUT 可用约定延迟；激励与结束判据放在 TB。[设计约定与边界激励](references/rtl-contracts.md)

## 注释与交付

与[代码分类](../readable-verilog-classify/SKILL.md)一同按硬件职责排列声明、连线和过程。对每个 always 写明本块的更新条件和用途。交回本批源码前逐模块核对英中头、接口与内部区域、端口尾注及各组和块的说明。按实际驱动、采样条件写明用途。

- 每个 module 独立英中双语头，英文在前。功能、接口、时序、模块名、版本与依赖须一致。作者、日期、路径、修订历史来自已核实资料。模块修订号用 `V主版本.次版本`；新模块可从 V1.0 记录创建；兼容修正建议升次版本，重大接口、行为或架构变化建议升主版本，由负责人确认后同步两段历史。
- 正文及区域标题用确认的 `comment_language`；未定时先确认 Chinese（默认）、English 或自定义语言。用 `//` 说明用途，保留标识符和协议术语。参数/端口尾注说明单位、取值、条件或位段；关键过程、实例、generate 与状态转移的说明紧贴实体，不给单纯 begin/end 堆叠注释。按职责分开放置声明、输出连线和处理逻辑；formatter 统一居中 46 列的区域标题。[接口、双语头与代码位置](references/interface-standard.md)
- 交付 `<module>.v` 及对应接口/时序说明，执行[排版](../readable-verilog-format/SKILL.md)和[静态审查](../readable-verilog-review/SKILL.md)。接口或时序仍有歧义时退回[规格](../readable-verilog-spec/SKILL.md)确认；接口与 golden 已定时，[验证](../readable-verilog-verify/SKILL.md)可同时准备独立 TB，按排版、审查后的源清单运行；已有期望向量可用 `run-workflow` 对照实际采样。[完整流程](references/full-workflow.md)
