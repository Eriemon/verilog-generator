# 规格与场景

第一次填写时，用 `init-spec` 回执的 `authoring.example` 对照一份可直接校验的[采样寄存器规格](../scripts/specs/templates/sample-register.json)。同一回执给出标准总线端点的字段、参数默认值写法和外部工具位置。

**从验收场景绘图。** 在功能图的 `id/feature/initial_state/input_condition/effect` 之外，加上 `"model_case":"hold_word","signals":["en","q"],"start_cycle":0,"cycles":3`，即可选用下例前三拍。省略窗口时显示整例。每个输入使用该拍激励；输出仅在该拍有独立检查点时显示预期值。阴影表示未指定或未知，不能当作输出保持。所选窗口至少包含一个所列输出的检查点。`signals`、`samples` 和手写 WaveJSON 是不同的波形来源；选用其中之一。原有 `clock` 边沿标注仍可用于展示时钟。

同一组稀疏场景可在工程顶层填写 `input_defaults`，如 `{"reset":1,"en":0,"d":0}`。它给 model_top 的各场景提供独立初始值；场景第 0 拍的 set 覆盖共享值，以后逐拍保持或更新。稠密 inputs 原样保留。缺初值时按报错只补对应信号；先依据端口有效极性和驱动约定确定初值。总线矩阵的位段激励按实际通道索引打包，例如第 m 路地址移位 m × C_ADDR_W；用一个命中和一个不命中例核对掩码语义再扩展。

模块头可覆盖的 `parameter` 从规格开始按 `C_XXXX` 命名。例如 AXI 端口数量写作 `C_MST_N` 和 `C_SLV_N`；派生配置的默认表达式写作 `$clog2(C_MST_N)` 或 `C_DATA_W/8`。端口位宽和 `model_cases[].parameters` 使用声明中的完整名称。模块内 `localparam` 的名称不加 `C_`，表达式中引用的模块头参数保留 `C_`。厂商 IP 的 formal 使用其原始拼写。

**长激励只写变化拍。** 在一个 model_cases 场景中，原有 `inputs` 逐拍数组与以下写法任选其一。第 0 拍与顶层 input_defaults 共同声明该稀疏场景驱动的全部信号；后续 `set` 在所列拍生效，其余信号保持到下一次变化。拍号从 0 开始，须严格递增且小于 cycles。检查点仍是由需求确定的沿后期望。

```json
{"id":"hold_word","cycles":64,
 "input_changes":[{"cycle":0,"set":{"reset":1,"en":0,"d":0}},
                  {"cycle":1,"set":{"reset":0,"en":1,"d":60}},
                  {"cycle":2,"set":{"en":0,"d":165}}],
 "checks":[{"cycle":0,"outputs":{"q":0}},{"cycle":1,"outputs":{"q":60}},{"cycle":63,"outputs":{"q":60}}]}
```

此例用三条记录表示 64 拍。规格工具负责展开，模型和导出的检查点文件仍使用逐拍 inputs。规格阶段可据协议手推复位、首个有效样本、停顿保持等代表性检查点；将完整行为实现留给正式确认后的模型阶段。

功能块 `implementation[].kind` 取 `combinational`、`sequential` 或 `instance`。绑定 model_case 的 samples 默认与激励等长；短波形用 `"start_cycle": 154` 表示从场景的第 154 拍开始，按实际原始拍号核对窗口内输入及已有输出检查点，完整激励与其他检查点仍参与验证。

若载荷只在某个可观察输出有效时有定义，在载荷端口写 `"valid_when": {"port": "o_rx_empty", "equals": 0}`。有效标志须为无条件核对的单比特输出。两侧标志均为已知无效值时允许载荷不同；显式 model_cases 检查点继续生效。将“空时无定义”和“空时必须输出零”的差异提交规格讨论。

原生视频级以 Video 为接口类型，逐项确认 i_video_clk、i_video_hsync、i_video_vsync、i_video_vde、i_video_data 和对应的四个 o_video_* 输出；填入颜色分量、每分量位数、每拍像素数、lane 顺序、行场极性及有效像素的延迟。做显示或采集桥接时，另列外部协议/IP 用户口及缓冲、速率匹配和丢帧条件。

`ports[].width` 表示**位数**。固定 1 位写 `1`，参数化数据口写 `"C_DATA_WIDTH"`，字节选通写 `"C_DATA_WIDTH/8"`，其 RTL 声明可分别为 `[C_DATA_WIDTH-1:0]`、`[C_DATA_WIDTH/8-1:0]`。不要用“若干位”“按配置”代替表达式。参数表须给出本设计的默认值和允许集合，例如 C_DATA_WIDTH 默认 32、支持 32/64，两种配置的选通分别为 4/8 位。数值参数可用于整数算术、条件表达式及 `$clog2`，结果须为确定的正整数。非整字节数据、单 lane、禁用可选字段等按协议另定；不能生成零宽端口。讨论时逐模块核对地址、数据、使能、ID 和侧带，注明有/无符号、lane/位序及取样点。

模块含标准接口时，`bus_interfaces` 的每项给出接口名、协议、角色及事务条件，例如 `{"name":"cfg","protocol":"AXI4-Lite","role":"subordinate","transfer":"分别在 AW、W 握手后配对提交一次寄存器写","clock":"aclk"}`。用户定义的协议提供版本或参考文档，再确定验收条件。

讨论范围见[规格技能的确认事项表](../SKILL.md)。把已选并行度、缓冲边界、状态优先级等具体决定写入对应模块的 `implementation`、`cycle_behavior`、`constraints` 或 `corner_cases`，并把能区分方案的输入和期望结果写入波形或模型检查点。

从[模块模板](../scripts/specs/templates/module-spec.json)起草。单模块用 `name` 和有序 `ports`，多模块用 `modules`，顶层 `model_top` 指定对拍对象。

| 模板项 | 必须说明的设计事实 |
|---|---|
| `name / description` | 模块的功能名、输入如何变换成输出、责任边界。 |
| `parameters` | 各参数名称、默认值、合法范围、含义、对位宽/资源/延迟的影响。参数交叉约束入 `constraints`；固定设计用 `[]`。 |
| `ports` | 每个信号的名称、方向、位宽或表达式、类型、用途、所属时钟域、触发方式、有效电平、采样或保持条件。 |
| `clock_reset / cycle_behavior` | 时钟沿、复位有效极性、同步或异步、释放、输出初态；正常/停顿/冲突时哪一拍生效。组合模块明确无状态并写明传播关系。 |
| `constraints / corner_cases` | 模块的约束、边界行为各用一个字符串数组，一条约定写成一句；`cycle_behavior` 则用一段非空文本。 |
| `implementation` | 按功能块说明输入条件、算法或数据路径、状态转移、更新优先级，以及驱动的信号或内部状态。通过这些条款应能独立编写模型。 |
| `timing_diagrams` | 每个模块至少一个可生成 WaveDrom 的场景，用逐拍 `samples` 或原生 `wavejson.signal`。可附 `ascii_waveform`，在 Markdown 中逐行保留，用于标出边沿与采样归属。 |
| `model_cases` | 建模任务的逐拍激励、参数组合、独立输出检查点以及对应拍号；选择能区分不同解释的边界。 |

`kind` 取 clock/reset/data/control/status。`domain` 填实际时钟端口名，或 comb/async/external。`event` 取 posedge/negedge/both_edges/level/async；说明该信号的采样或更新事件。`active` 取 high/low/both/data；总线载荷写 data，另在 condition 中说明何时有效。异步复位的断言边沿、释放方式在 condition 中写清。不得为纯组合端口虚构采样沿。

下面为时钟沿后观察的使能寄存器示例。逐拍输入同时供 Python 模型和 testbench 驱动；每个场景独立开始，首拍建立已知状态。多时钟设计在激励中明确哪个域发生采样事件。

<div align="center">

![上升沿复位、采入、保持三个周期的 WaveDrom 时序图](hold.svg)

</div>

[完整的可执行规格 JSON](capture-spec.json) 包含三个独立可重放场景。

capture 寄存器教学示例的[规格 Markdown](../examples/capture-spec.md)、[规格 PDF](../examples/capture-spec.pdf)和[规格 DOC](../examples/capture-spec.doc)展示三组逐拍输入、验收点、对应功能及真实波形。README 演示工程的实际交付见 [I²S 主发送器规格 PDF](../examples/i2s-tx/spec.pdf)。

每张图在 `feature` 里命名可观察功能，`initial_state` 给出初态，`input_condition` 解释为何选这些输入，`effect` 指出采样点上的预期结果及其原因。可用 `model_case` 绑定同一功能的逐拍模型测试。下表的三组输入分别区分保持、连续覆盖和复位优先，不能用同一张泛化的正常波形替代。

| 功能 | 输入组合 | 对应的沿后输出 |
|:---:|:---:|:---:|
| 采入后保持 | 先采入 60，再令 en=0 并把 d 改为 165 | q 仍为 60 |
| 连续采入 | en 连续为 1，d 依次为 18、52 | 相邻两拍 q 依次为 18、52 |
| 同拍清零优先 | q 已为 90，reset=en=1 且 d=255 | 冲突沿 q=0；释放后首个使能沿可采入 17 |


`timing_diagrams` 也接受手写 `wavejson.signal`，例如多时钟图、分组或边沿连线。波形使用同一组信号，连续同值生成保持符，多位载荷生成数据标签。`model_cases` 位于规格顶层，场景可附 `parameters`；每个场景至少一个来自规格的输出检查点，cycle 从 0 开始。输出名与所选模块的 output/inout 一致。正文展示波形以及关键拍的输入变化和期望结果；独立模型场景可用 `description` 说明刺激目的。

本次需要约束实现目标时，在工程顶层填写 implementation_target；通用 RTL 可以省略平台。例如通用寄存器可选 {"kind":"fpga"} 并使用推断。指定器件时可写 {"kind":"fpga","vendor":"AMD","family":"Artix-7","part":"xc7a35tcsg324-1","tool":"Vivado 2024.1"}。ASIC 和纯仿真分别选 asic、simulation。模块 implementation 中记录所用工艺宏、器件专用资源或仿真模型。

仿真与综合分别记录。工程顶层 `implementation_target.simulator` 记录仿真器，`implementation_target.tool` 记录综合器。套件 `iverilog` 和 `无需综合` 免填相应位置；其他选择分别在 `simulator_path`、`tool_path` 填运行主机的安装目录或可执行文件路径。路径由用户提供或确认，远程环境注明主机。版本、已有回归命令和自检判据写在模块 `constraints` 中；`constraints` 记录约束入口、器件或目标库、指标及其报告阶段。例：“普通 RTL 功能仿真用套件 Icarus；FPGA 时序验收采用工程指定的 Vivado 版本及 XDC，以实现后报告为准。” 实测时将检测到的版本和运行日志与规格约定核对。

注释语言是工程级字段。例如 `"comment_language": "English"`。自定义语言填写具体名称或约定，如 `"comment_language":"日本語"`。在规格讨论时按需将预计使用的分区译名填入工程顶层 region_titles，如 `{"输出信号连线":"出力接続"}`，并在格式化时传入该规格。中文及英文有内置标准标题。用户自定的功能标题由作者按所选语言填写。

可选的工程顶层 model_dependencies 是供 golden 缓存使用的完整文件清单，路径相对 model.py 所在目录。动态或不能穷举时不填，模型仍可运行。

标量保持与真实脉冲：逐拍数据 0、1、1、0、0、1、1、0 编为 `01.0.1.0`；`010` 的单拍高脉冲保留两条沿。显式 WaveJSON 也按标量保持规则规范化，分组、节点和间隔符保留。需要展示拍内毛刺时，按足够细的时间分辨率明确画出两个沿。时钟轨迹用 p/n 等时钟符号，总线每个数据标签占用自己的数据槽。[WaveDrom 时序语法](https://wavedrom.com/tutorial.html)

每个模型场景可选 illustrate_cycle（本例已有检查点的拍号）指定读图焦点。自动图保留相邻关键事件的真实拍号，最多六列、三路输入和三路预期输出；仅展示选定窗口。case 的全部输入、参数及检查点另存 JSON。人工 timing_diagrams 应按功能生成少量可读图，每图配独立的 effect，说明采样拍与输出。
