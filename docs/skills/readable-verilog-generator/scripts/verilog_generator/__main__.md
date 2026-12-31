# 命令入口

`main` 将默认受阻记录放在工作区允许的 `reports/verification-blocked.md`。dispatch 从工程根定位，独立 verify 和 run-workflow 从当前调用目录定位。编译诊断和异常处理共用同一约定。显式 `--blocked-markdown` 仍优先，修复编译错误后可在原目录直接续跑。

`run-workflow` 将可选的 `--pass-marker` 和 `--fail-marker` 成对传给 `deliver`，旧向量流程可同时省略。独立 `verify` 的 `verification_summary` 复用与判定相同的 `failure_line`，保留失败标记后的拍号和期望值，以免摘要丢掉冒号后的诊断。

fpga 子命令将可选的 vendor、family、part 和 resource 交给器件目录解析。目录浏览和唯一命中退出 0，有歧义、组合矛盾或未知输入返回结构化说明并退出 1。

init-spec 的 JSON 回执用单行输出，让完整示例和字段约定在同一个工具结果中可见。回执中的示例可以单独保存并校验，实际写入工程的文件使用命令参数和待填写模板。

DSH 正式送审简报先输出 status 和 next_action。宿主从 next_action.question 和 next_action.spec_files 展示同版正文，并调用指定工具；documents、spec_files 和 question 只在该行动项中输出一次。完整报告仍保留接口细节和顶层字段。

`compact_report` 从完整设计计划提取当前阶段和对应验收条件。正式送审时保留版本、每份规格链接及等待动作，完整端口表由 Markdown 和原始报告提供，存在协议改名建议时单独列出。写 TB 的简报仅在行动项列出场景文件和输出端口，上一阶段的完整静态审查记录可从 report_path 读取。

独立 write-spec 的 --fix-parameter-names 用于新草稿及新的输出目录。先检查调用范围，再按模块归一化参数，复用 deliver 渲染修正后的规格，同时返回 parameter_renames。普通 write-spec 和 run-workflow 继续只读消费输入规格。

DSH `dispatch --brief` 的规格范围问答只保留可展示的问题及原生工具入口；已选问题的重复顶层文本和答复后的命令从简报副本移除。完整 last-run.json 保留后续动作，供原生工具收到真实答复时交接。正式规格文件清单继续显示。

DSH 首次派发携带 --dsh-session。`compact_report` 对有错误的草稿保留具体问题及前 12 条路径，省略重复的完整接口表，保留命名建议；所有细节仍在 report_path。`verification_summary` 复用 verify 已验证的轨迹行数；轨迹解析错误优先作为 diagnostic 返回。

`compact_report` 的简报保留 ask_user 的等待标志；在独立副本上为 after_user_reply 中的 dispatch 续跑命令追加 --brief，起草命令仍属于回复后的动作。

`dispatch --spec-question` 将题干与各答案作为独立参数收集，`--spec-input` 接收显式开放题，两者可按显示顺序混用。--spec-answered 在实际答复写入规格后结束这一批问答，和 --confirm 的正式批准分开进行。

`format --align-instance-columns` 对齐实例连接的括号；`--spec` 指定的规格顶层可设置同名布尔键 align_instance_columns。命令行显式打开对齐优先，普通多行布局为默认值。

`init-spec --simulator <名称> --synthesis-tool <名称>` 将选项传给 create_draft。两个参数均可省略，未选择的软件不写入规格；内置功能仿真的执行工具仍为 Icarus。多模块工程共用已记录的选择。

`dispatch --task-type` 接受 design、debug、optimize，和目标、原版源清单一起交给调度器。简报保留任务类型、现状规格路径和专项步骤。

`bus` 无参数列出协议，重复传 `--protocol` 查询多个端点。dispatch 接受同名选项，在尚未形成规格时即可协作；后续从模块 bus_interfaces 读取。未收录协议返回待补的规范名称。

`workspace --work-dir` 检查目录与源清单，`--init` 初始化或补齐。 `manual --work-dir` 通过 manual_audit 返回独立总册位置、对应设计摘要、缺项及逐文件说明清单，`--export --spec-md` 消费一份或多份确认稿，输出规格册、实现册和逐文件 DOC/PDF。完整 dispatch 只在对拍与手册交付都通过时返回 complete。

`diagnose` 接受仿真或综合阶段、输入日志或问题描述、源清单和可选实例信号。它返回报告位置、直接驱动、父层候选和工作范围。退出 0 表示找到可报告的定位证据，1 表示需要消除歧义或补输入，2 表示调用错误，退出码不表示设计已修复。

`format --check-regions` 输出文件、原始行号、规则与修正提示；退出 0 表示已检查且无发现，1 表示有发现，2 表示无法完整检查。使用 `--regions-only` 输出仅区域注释的 diff，配合 `--write` 原子写回。

`init-spec --module <名称> --out <路径>` 按模板起草；重复模块选项得到分模块规格，空字段须在讨论阶段补齐。

`dispatch` 将工作目录、规格确认/退回决定、源清单、顶层及自检标记传给总技能调度器。0 为完成，1 为已生成下一项任务，2 为调用或依赖错误。`run-model` 独立执行 spec 中的场景，只在通过时将 golden.json 放入新的输出目录。

自检台可随 `verify --run` 同时传 `--pass-marker` 和 `--fail-marker`。CLI 将标记传给仿真后端，按进程及自检结果返回 0 或 1。仅传一个标记、两个相同标记或编译模式传标记均为参数错误，退出 2。

`write-spec` 输出已确认规格的 Markdown 与 WaveJSON。`run-workflow` 要求显式提供 RTL、testbench 顶层和参考向量，通过 `workflows.full.deliver` 比较真实仿真轨迹并写报告。

`main` 分派 format、review、verify。format 默认输出 diff，仅 --write 替换源码。审查和验证输出 JSON，0 表示已执行步骤通过，1 表示发现问题，2 表示输入、工具或执行错误。

comment-check；它从编辑技能加载 compare，分别报告代码签名与普通注释变化。

bus-ports 接收 --top、可选的 --instance、--veo、-I 和一个或多个源文件，交给总线技能的 inspect_ports。JSON 中区分声明、模板中额外的连接以及显式留空的端口。

`compact_report` 在 dispatch、run-model 和 run-workflow 的默认输出里返回证据路径、状态和失败位置。完整仿真日志和逐拍值分别保存在 last-run.json、golden.json 或 report.json；`--full-report` 保留原标准输出。`dispatch --design-only` 到达 design_verified 时退出 0。

init-spec 的 --target 接受 fpga、asic、simulation，并写入草稿。省略时留空，由首次规格讨论确认。dispatch 的输出包含来自当前规格的实际目标。

dispatch 把 --goal 作为交付目标。交付开关是三态：未指定时沿用任务记录，--design-only 和 --with-manuals 显式选定终点。--host-goal-file 接收包含 goal 的原生 JSON，文件名 - 表示标准输入。

init-spec 的 --comment-language 接受含空格的自定义语言。format --spec 读取同一工程的语言和 region_titles 配置，供预览、写回和区域检查共用。

新任务省略两个交付范围开关即采用完整出版范围；--with-manuals 也可用于恢复此前显式缩减的任务。

compact_report 在目标与交付范围相同的续跑中省去 plan.stages；完整报告文件和 --full-report 始终保留阶段清单。

`dispatch --brief` 用于宿主按步执行。已有 last-run.json 时，`compact_report` 从回显中省去全程计划、持久任务和工作区摘要，保留当前问题、协作条件、入口与 `next_action`。返回动作中的 dispatch 命令自动延续简报模式；独立子命令沿用各自参数。工作区布局冲突时尚无本轮落盘报告，直接返回诊断。

`verify --report-dir <目录>` 先按正常路径编译或仿真。`verification_summary` 将已返回的完整 stages 写入目录中的唯一 JSON 文件，成功与失败的多次运行可分别复查。stdout 给出该路径、编译和仿真退出码、自检结果及仿真 stdout 的 RVG_TRACE 行数。失败时优先返回实际失败标记，其次返回工具错误，单条诊断最多 500 字符。参数、工具启动或超时异常仍走 CLI 的错误出口。省略该选项继续在 stdout 返回完整报告。

run-model、run-workflow 在运行模型或写入结果前调用 require_model_approval。verify 和 dispatch 可用 `--blocked-markdown` 指定问题回应文件；编译和执行失败、不可解析的轨迹或工具未能启动时将实际命令与诊断追加到 Markdown，保留原失败状态。verify 的简报给出完整日志和已生成的阻塞回应路径。

compact_report 的 brief 回执保留 stage_progress（当前阶段和编号）；任务清单在非 DSH 回执的 todos 或 DSH 的 next_action.stage_update.arguments.todos 中、当前主责以及 active_skills 的 role、when、entry、handoff_to。阶段显示沿用原生 todo_write，与规格批准分别处理。

review 默认写回可定位的标题和尾注对齐，随后报告剩余问题。--check-only 用于只读分析；两种模式均输出 always 多目标建议。

dispatch 的 `--precision-search ACTION TOKEN` 接收当前交接中的动作和一次性标识。yes、no 为用户选择，run 在有授权并准备好输入时执行，keep 表示保留当前规格。main 仅转交参数，授权状态和基准核对由 dispatch 负责。brief 输出保留 next_action 的命令和输入位置。

格式化命令的 `--source` 可以重复。只在完整格式化时读取目标与指定文件建立端口定义索引，预览和 `--write` 都只针对位置参数指定的文件。缺少外部清单时只使用同文件定义。区域检查和仅修正区域不需要子模块。

format --style compact 或 relaxed 直接选择排版方式，独立调用缺省为 compact。dispatch --style 使用相同选项，但未传时沿用任务的选择。两者不写规格，--check-regions 与 --regions-only 不执行位宽转换。

schematic --work-dir 指定工程根。--source 和 -I 可重复指定输入文件及包含目录，--top 指定设计顶层，--port 为零时请求空闲端口。解析成功后调用 schematic.server.serve 并打印本机访问地址。该入口不启动完整设计任务。

schematic 命令启动本地工作台。浏览、源码定位、预览和保存布局均不改动 RTL。参数面板的应用并保存经服务端校验后才写入工程源码。

dispatch 的 --check-edits 和 --ack-edits TOKEN 为互斥操作，仅检查或审阅当前工程修订，不推进阶段。待处理时返回 review_user_edits 及差异，退出码为 1。无待处理项或审阅成功返回 0。CLI 原样保留这三类回执，不把它们误指向旧 last-run.json。

--start-review TOKEN 与检查和确认互斥。--review-file 读取 UTF-8 JSON 数组，- 使用标准输入，与 --ack-edits 同用。保留等待回复和审阅中的动作，不覆盖正常调度记录。
