# 完整设计调度回归

`test_review_window_excludes_later_manual_samples` 让读图焦点落在手写波形窗口外，要求送审表只显示窗口内检查值。`test_partial_resume_retains_source_order_and_bench` 先设置逆字母顺序的 RTL 和自定义标记，仅追加排版原因，检查顺序和 TB 仍在。再切换顶层、重选源码和改变目标，检查旧标记及旧清单的失效边界。

`test_conflicting_fpga_target_is_not_sent_for_approval` 逐对构造厂商、系列和料号冲突，并用目录外的自定义料号作对照。`test_review_assets_must_stay_bound_after_confirmation` 在临时工程替换 SVG、WaveJSON、场景文件和已批准的 Markdown，要求确认与独立建模拒绝变化，恢复原字节后可继续。已有示例变更的测试还检查差异文件在审批前被替换的情况。

`test_revision_model_retry_and_rtl_trace` 将反相器改为直通，让 TB 独立计算正确的参考值。分别移除和保留 DUT 实例，两次均须因无法追溯采样而退回。恢复真实采样后，检查进行中的成功提示和带冒号的失败行均不能通过。指定 XSim 时只返回外部验收动作，不能给出完成目标的建议。测试仅替代人工窗口，实际执行 Icarus 与 WaveDrom。

在已生成 golden 的设计中，对带 `localparam C_MASK` 的 RTL 排版后续跑，断言调度返回 `repair_interface` 并指明 `C_MASK`。换为符合命名要求的 RTL 后，按原流程进入 testbench 阶段。

正式送审阶段只派发 spec 展示正文。篡改 Markdown 的测试验证确认仍绑定展示版本，修订后须再次展示。

空工程派发后直接放入完整的 capture 规格，分别重试普通调度、确认和无题批的答复。测试检查仍须选题、单选项命令可执行、DSH 要求本批真实回执，且原稿字节完整。旧任务快照删除新字段后须从上一次选题报告恢复。

完整设计用例通过 CLI 对比正式送审的全量报告与简报，验证阶段、完成条件、链接及落盘的接口表。进入 write_testbench 时读取行动项给出的场景文件，核对其顺序和内容与规格一致，并检查实际 DUT 名和输出端口。

`test_spec_choice_cli_batched_on_first_dispatch` 走实际 CLI，核对一次提交选择与开放题、选项展示、同批恢复、增加问题后换批次，以及误将无候选题目传入选择题参数时的引导。

DSH 批次测试同时核对简报在真实答复前只暴露等待动作，完整报告仍保存答复后的命令；原始报告不会因生成简报被修改。

生成、编辑与文档修补检查 classify 的实际入口；端到端用例在同一规格下引入无注释的组合 always，核对 document_always 与源文件行号，补充说明后恢复 TB 阶段。

正式确认用例核对修订目录中实际 Markdown 文件、问题中的文件链接及简报输出；在展示后篡改正文会被拒绝，恢复原字节后可继续正常确认。

RTL 撰写交接回归同时核对 pipeline 条件协作入口存在，并能从总技能目录解析到实际文件。

完整工作流的错误轨迹用例核对 TB 修复交接与首个坏值位置。DSH 规格问答回归使用独立临时工作区，检查缺失回执、错误会话、拒绝答复不能清除问题，正确的同批答复才允许进入草稿阶段。

首轮 I²S 用例检查主责选出的时隙位宽、欠载策略两题均进入实际 ask_user 文本。再次调度保留原题，创建草稿后仍等待回答，未回答时拒绝 --confirm；答复后恢复草稿编辑。

`test_simulation_only_skips_synthesis_questions` 以功能仿真任务进入草稿，检查首轮没有预设问卷，续跑只保留已选的 simulation 和 iverilog。`test_revision_model_retry_and_rtl_trace` 从无平台字段的可移植 RTL 规格进入正式确认，并在确认后运行模型与验证。对未确认的同一版本连续调用实际 CLI（完整、brief 输出），两次均须停在 await_confirmation。

`test_first_action_replays_into_path_specific_draft_feedback` 验证最小 init-spec 命令无需平台或软件，且草稿未写入未经选择的工具。`test_external_tools_require_their_own_locations` 验证 Icarus + DC 只问 DC 路径，改用 XSim 只补仿真路径，选择其他须填实际名称，填写后恢复正常编辑。

`test_revision_model_retry_and_rtl_trace` 核对正式确认动作包含本设计的约定表展示指令、面向用户的明确确认问题，以及绑定同一 revision 的批准命令。现有续跑场景覆盖拒绝旧版本与规格变更后再次确认。

确认请求须携带逐模块接口清单。用组合模块核对端口顺序、方向和实际展开位数。

对规格确认和手册阶段分别核对主责、协作技能及 workspace 的阶段任务。

已有根布局的回归在逐拍通过后检查 design_verified=true、下一技能为 manual、整体仍未完成。源码说明与实际导出发生在功能验收之后。

RTL 对拍失败时核对下一任务为 debug，并断言报告锁定 TB 中实际 DUT 实例的失配输出。

模板回归验证多模块展开、未填字段不能进入模型以及原文件不被覆盖。调度回归还分别删除域、触发方式、有效电平和使用条件，确认每种缺项都留在讨论阶段；修改模型和篡改缓存分别验证重新冻结与重建。

`test_revision_model_retry_and_rtl_trace` 在临时工程建立独立的组合设计。顺序核对规格讨论稿与 WaveJSON、旧确认拒绝、模型主动退回、失败锚点不能冻结 golden、修复后的逐拍输出、排版交接、自检顶层缺失及补全后的真实 Icarus 对拍。修改 DUT 后核对首个失配拍；退回规格后保留历史 golden 并阻止当前验收。

对同一组源码先走 design-only，再走完整出版；在重试时使任何新仿真都触发测试失败。验证 CLI 摘要省略逐拍日志且报告文件仍有原始数据，随后增加 include 目录，确认重新运行仿真。

实现目标回归覆盖空目标、无效目标、多模块继承、三个目标的调度以及 FPGA 与总线技能同时进入活动列表。

TB 引用不存在的模块时，实际 Icarus 编译失败。回归核对只有一个执行阶段，调度结果指向 diagnose_structure，定位结果标为 elaboration。

回归从空工程显式登记交付目标与协议，再省略参数续跑；覆盖 Codex 和 DSH 原生目标回读、冲突及暂停的分派。真实 RTL 对拍通过后只对同一活动目标返回宿主完成动作；扩展到手册交付时，待出版状态继续保持活动。

使用不同默认标准输入编码运行子进程，核对 UTF-8 JSON 的中文原生 Goal 与命令行目标能准确匹配。

核对已给目标时首轮展示范围问题、注释语言随规格记录、旧规格默认中文和多模块工程级继承；续跑读取同一选择。

普通新设计不传交付范围参数：测试先确认 spec，再实际运行 RTL/TB；代码手册缺失时须进入 write_manuals，宿主 Goal 继续，不能产生交付完成回执。

回归用真实生成草稿重放 next_action，并检查字段路径、责任归属及重复计划的压缩。用读取外部 offset.txt 的 capture 模型复现被缓存的旧期望；检查已声明/未声明输入的失配、历史保留、文件缺失与缓存命中。

`test_writing_actions_require_compact_before_work` 检查写 RTL、修 RTL 和撰写测试台的必读入口，并验证 brief 输出保留主责、compact、workspace，以及写 RTL 和修 RTL 的 classify 入口。排版预览只有创建或移动文件时才要求装载 workspace。端到端调度用例在模型冻结后通过真实的 `dispatch --brief` CLI 核对 `write_rtl` 的完整必读清单。

协作回归在空草稿和含 FPGA/SPI 的 RTL 实现阶段检查状态机、always、单语句紧凑写法、总线和器件专项的入场条件、技能入口相对路径和回交主责。

草稿回归核对无回复时重复调度仍等待、未生成规格，以及 after_user_reply 中的 prepare_spec 和 edit_spec 的续跑命令定位同一工程。简报沿用 --brief，init-spec 命令保持自身参数；原有报告继续提供完整阶段计划。

`test_changed_examples_need_fresh_user_approval` 模拟人接受初版、拒绝新示例，检查旧摘要被拒、差异文件包含新增示例、独立模型执行被阻断且原快照字节不变。其他设计流正例仅在测试边界替换本机用户窗口。

协作回归核对生成 RTL 阶段返回三个新的按需专项入口、触发条件及交回主责；流程样例的连续赋值提供与当前行为一致的组说明。

写 RTL 的回归同时检查 pipeline 与 compact/classify 的必读入口。已冻结 golden 后提供未分级的过程归约，检查调度转为 repair_comb_path，brief 动作含静态路径和流水化技能入口。

保留版式用例在端口无尾注时仍须返回 document_blocks；补齐用途尾注后继续原有验收。

brief 回执须保留当前阶段编号、任务清单及协作角色；确认过程中保持原有用户批准动作。

实现回执断言包含头注自查。保留布局的源文件遗漏模块头或端口注释时，应返回 document_blocks 及对应的规则与行号；完整头的对照组继续验证后续交接。

默认和 keep-layout 两条路径都将缺头的原件退回编辑；只有错列时自动写回并直接进入 TB 阶段。多目标时序块的建议在 brief 回执保留，流程可继续验证。

送审测试直接断言 question 中存在三列表，并比较 brief 与完整回执的正文。多模块用例复核明确关联的观察窗口、场景隔离与改版后的内容。

回归检查新 TB 的实际源路径、顶层、镜像说明路径和成功/失败标记；已有自定义文件和顶层沿用原传入值。用于测试结构错误或轨迹错误的自检台先提供有效注释，使各用例能到达目标阶段。

`test_revision_model_retry_and_rtl_trace` 在确认阶段打开实际生成的模块 Markdown，核对“模块概述”入口，再沿用原测试对当前文件内容和确认版本的绑定检查。

送审资产用例同时修改并还原架构 SVG，检查确认与建模会拒绝错版图片。涉及 golden、外部工具交接与 RTL 实现的用例模拟用户对精度问题答复 no，确保拒绝后既有工作流照常进行。

真实对拍完成后，test_revision_model_retry_and_rtl_trace 断言 write_manuals 的下一步明确给出 docs/manual.md、缺项、存在的规格正文和验证报告路径。

test_revision_model_retry_and_rtl_trace 在自检通过、手册未完成的交接处核对实际测试台路径、仿真顶层、功能判定及来源问题清单，保证完整调度能把已有结果交给作者。

test_coverage_requests_review_without_changing_verdict 比较有无分支覆盖疑点时的 next_action，确认核查时加入验证技能且保留既有工作区、手册和仿真判定。

test_format_handoff_preserves_port_definition_sources 区分需要格式化的父文件和只读的端口定义来源。检查下一步保留完整源码顺序并提示重复传入 --source。

首轮问答用例验证已登记问题的顺序和默认值，执行命令行续跑，检查 code_style 在同一工程内保存、补问不再重复、规格字节不变。DSH 用例通过匹配当前挑战的回执验证宽松版选项。
