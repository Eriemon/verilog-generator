# 规格产物

port_width 仅绑定规格或当前实例的数值参数，使用 pyslang 原生常量表达式求值；未知参数、循环引用、非整数和非正结果带端口位置报错。width 表示位数。interface_summary 汇总逐模块的参数、接口、端口与默认展开位数，未完成草稿保留具体待定项。Markdown 对参数化端口同时显示原式和默认位数。

可选 bus_interfaces 按接口记录名称、协议、角色及事务条件；补充的版本、时钟、端口和配置随接口表渲染，模块级端口契约仍为具体引脚依据。

每个功能示例用波形与读图说明呈现初态、输入变化和可观察效果。绑定 model_case 时核对采样长度、同名输入和独立输出检查点。信号接口用三列呈现信号、方向与位宽、功能与采样条件；参数表合并默认值与范围。center_illustrations 为图片创建居中段落，为表格生成 Markdown 对齐行并隔开下一标题。

`readable_value` 将列表、接口补充字段和结构化约束展开为中文条目或键值说明。`write_case_wave` 为没有匹配时序图的模型场景收集首末拍、输入变化拍和检查点，每图最多八个采样点。首行写真实拍号，同宽列表示事件顺序；每个输出只显示规格给定的值，未指定处标为未知。`case_notes` 以文字列出场景参数、拍号与独立预期。`write_wave` 保存可复用的 WaveJSON，调用已有 WaveDrom 生成 SVG，核对图形格式后在正文引用。原始 JSON 和逐拍序列留在机器输入和附件中。

`create_draft` 从随包模板创建单模块或多模块的待讨论文档，已有同名文件不会被覆盖。`validate_contract` 核对逐模块功能、参数、端口的电平/边沿/域、功能块的输入与驱动对象，以及必要的 WaveDrom 场景。新模板声明 schema，渲染时即校验；旧规格仍可单独渲染，进入模型或完整调度前同样必须补齐行为契约。`diagram_wave` 统一接收手写 WaveJSON 和逐拍采样，保留分组波形，拒绝没有信号轨迹的图。Markdown 支持附加独立的字符时序图。逐拍表的可选 clock 指定时钟名和采样边沿，生成 p 或 n 时钟轨迹。完整调度须拿到实际 SVG 后才能确认规格。

`identifier` 限定模块与场景标识符。`load_spec` 读取单模块或 modules 数组，核对端口方向与唯一性，并将顶层的模型场景展示在对应模块文档中。`wave_from_samples` 逐列编码采样表，对保持值、单比特、总线标签采用 WaveJSON 表示。`write_specs` 在输出目录按模块保存规格 Markdown 和波形 JSON；已有 wavedrom 命令时在每张图的目录调用它，验证返回的 SVG 后保存。支持已有的手写 WaveJSON。

create_draft 把可选实现目标写入规格顶层；多模块仅保留一份。implementation_target 检查类别和字段类型，load_spec 将工程设置传给每个模块的手册，write_specs 输出可审阅的实现目标章节。旧规格仍可单独读取和导出；调度要求先补齐目标。

comment_language 读取工程级单行语言名并规范中英文别名。create_draft 只在工程顶层保存选择；load_spec 将其传给各模块，write_specs 在规格 Markdown 中展示；旧规格默认 Chinese。

draft_issues 为未通过验证的草稿按 JSON 路径汇总缺项，区分需从已有事实填写的内容与未解决才需询问用户的行为选择。它提供修复建议，原 validate_contract 仍负责决定是否接受规格。

wave_from_samples 将单比特数值与相同的字符串采样统一比较。diagram_wave 使用 scalar_holds 递归处理手写 WaveJSON 的普通和分组轨迹，只把重复的 0/1 编为保持点，保留采样数、间隔、真实边沿及数据、时钟、节点和相位。生成输出使用新对象，规格原文不改写。
