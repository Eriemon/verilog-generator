# 规格产物

参数名校验与 parameter_names.py 共用 config_name，使自动修正结果与严格读取的命名规则一致。只读严格加载保留错误报告；新草稿写回由设计调度或 write-spec 的显式修正选项负责。

`parameter_name_issues` 按单模块或多模块的参数表收集不符合 C_XXXX 的非空公开参数名，给出字段路径及建议名称，并检查场景覆盖是否仍引用旧名。draft_issues 用这些结果指导规格主责修改；严格 load_spec 对原生及旧规格均执行此检查，阻止不合规的配置表进入 write-spec、模型或正式批准。宽松读取仍可定位原始接口。

`expand_case_inputs` 在严格 load_spec 时把 cycles 和按拍排序的 input_changes 展开为各自独立的逐拍输入字典，保留参数、检查点和描述。第 0 拍的 set 覆盖显式 input_defaults，合并后须包含后续可更新的全部信号；宽总线可共用这张输入初值表。缺失时报告各场景的具体信号、拍号和修正位置，后续只更新变化项。拒绝两种表示并用、非正长度、缺少第 0 拍、乱序、越界或新出现的信号。原始 spec.json 用于版本摘要，展开结果供波形、场景文件、模型和 RTL 对拍使用。value_issues 和 draft_issues 按当前输入表示定位问题。

`value_issues` 一次汇总草稿中非法的 implementation.kind 和具名 model_case 波形长度问题，返回字段路径、实际值及期望。`wave_window` 为校验和展示使用原始拍号；默认等长，显式 start_cycle 需位于完整输入序列内。`valid_when_rules` 验证载荷和有效标志均为可观察输出，标志为无条件比较的单比特，激活值是 0 或 1；`write_specs` 把此条款和节选拍号渲染给用户确认。

`interface_summary` 在模块只声明 UART 端点时，对具有 RX/TX 形式的公开端口按实际方向建议完整协议名，放入 suggested_protocol_name。此提示供确认前核对，保留原接口记录。

`create_draft` 在工程顶层只保存已明确的实现平台、仿真与综合选择。`write_specs` 在只有软件而无平台时也会呈现已选软件。`tool_location_questions` 根据名称分别生成实际软件名或运行主机位置的追问，套件 Icarus 和无需综合免填。路径检查接受含目录分隔符的文本，远程路径在实际运行主机验证。严格 load_spec 在所选工具仍缺位置时报告问题。`write_specs` 把两种软件和位置用各自的标签写入规格。

port_width 仅绑定规格或当前实例的数值参数，使用 pyslang 原生常量表达式求值；未知参数、循环引用、非整数和非正结果带端口位置报错。width 表示位数。interface_summary 汇总逐模块的参数、接口、端口与默认展开位数，未完成草稿保留具体待定项。Markdown 对参数化端口同时显示原式和默认位数。

可选 bus_interfaces 按接口记录名称、协议、角色及事务条件；补充的版本、时钟、端口和配置随接口表渲染，模块级端口契约仍为具体引脚依据。

每个功能示例用波形与读图说明呈现初态、输入变化和可观察效果。绑定 model_case 时核对采样长度、同名输入和独立输出检查点。信号接口用三列呈现信号、方向与位宽、功能与采样条件；参数表合并默认值与范围。write_wave 以独立的 Markdown 图片行引用 SVG；center_tables 只调整表格对齐行和后续空行。图像的嵌入和段落居中由 Word 导出阶段处理。

`readable_value` 展开结构化字段，prose_points 按原有编号拆解行为步骤，或将长段分为完整句子。功能块区分输入、更新对象和行为。`write_wave` 输出 WaveJSON 与 SVG；图注紧随图形。

`create_draft` 从随包模板创建单模块或多模块的待讨论文档，已有同名文件不会被覆盖。`validate_contract` 核对逐模块功能、参数、端口的电平/边沿/域、功能块的输入与驱动对象，以及必要的 WaveDrom 场景。新模板声明 schema，渲染时即校验；旧规格仍可单独渲染，进入模型或完整调度前同样必须补齐行为契约。`diagram_wave` 统一接收手写 WaveJSON 和逐拍采样，保留分组波形，拒绝没有信号轨迹的图。Markdown 支持附加独立的字符时序图。逐拍表的可选 clock 指定时钟名和采样边沿，生成 p 或 n 时钟轨迹。完整调度须拿到实际 SVG 后才能确认规格。

`identifier` 限定模块与场景标识符。`load_spec` 读取单模块或 modules 数组，核对端口方向与唯一性，并将顶层的模型场景展示在对应模块文档中。`wave_from_samples` 逐列编码采样表，对保持值、单比特、总线标签采用 WaveJSON 表示。`write_specs` 在输出目录按模块保存规格 Markdown 和波形 JSON；已有 wavedrom 命令时在每张图的目录调用它，验证返回的 SVG 后保存。支持已有的手写 WaveJSON。

create_draft 把可选实现目标写入规格顶层；多模块仅保留一份。implementation_target 检查类别和字段类型，load_spec 将工程设置传给每个模块的手册，write_specs 输出可审阅的实现目标章节。旧规格仍可单独读取和导出；未指定实现平台的规格也可进入版本确认。

comment_language 读取工程级单行语言名并规范中英文别名。create_draft 只在工程顶层保存选择；load_spec 将其传给各模块，write_specs 在规格 Markdown 中展示；旧规格默认 Chinese。

draft_issues 为未通过验证的草稿按 JSON 路径汇总缺项，区分需从已有事实填写的内容与未解决才需询问用户的行为选择。它提供修复建议，原 validate_contract 仍负责决定是否接受规格。

wave_from_samples 将单比特数值与相同的字符串采样统一比较。diagram_wave 使用 scalar_holds 递归处理手写 WaveJSON 的普通和分组轨迹，只把重复的 0/1 编为保持点，保留采样数、间隔、真实边沿及数据、时钟、节点和相位。生成输出使用新对象，规格原文不改写。

write_case_wave 默认选择首次已知期望发生变化的检查拍，否则选择首个检查点；illustrate_cycle 可指定已有检查拍。围绕该点选择最多六个带拍号的事件和六个相关信号。输入优先显示附近发生变化的信号，预期仅来自独立检查点。输入说明与带期望值的图注紧邻图；完整模型场景另存 model_cases/<id>.json。绑定人工时序图的 case 复用该图并链接完整数据。

## 首稿和场景波形

`create_draft` 读取同目录 templates/sample-register.json，将完整的可校验示例及总线端点、参数默认值、工具位置说明放入 authoring。示例独立于草稿。草稿保留真实字段的空值，单模块默认展示稀疏激励和按场景取图的形状。多模块共用顶层 input_defaults 和 model_cases；各模块初始给出独立 samples 入口。

`load_spec` 展开 model_top 的稀疏激励后，`case_diagram` 按信号顺序从指定拍窗读取输入和同拍检查点，生成供现有校验与 WaveDrom 渲染复用的内存样本。源文件与模型预期不变。窗口越界、端口无效、混合两种数据源或缺少所选输出检查点会报告所在图。无值的拍显示为未知；已确认的旧规格继续用显式 samples 或 WaveJSON。
