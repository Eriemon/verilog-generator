# 总技能调度实现

`dispatch` 从结构审查结果选取当前设计维护的 RTL 文件中的 `parameter.prefix`，以 `repair_interface` 返回首个违规名字、文件、行号和完整 `parameter_findings`。编辑阶段同步修改声明与相应引用后，用同一源清单续跑；第三方库中的参数命名不会触发此步骤。

`assign_skills` 在 `implementation_target.kind == "fpga"` 的协作阶段将厂商确认结果、EDA 操作和器件资源交给 FPGA 子技能。规格阶段交接目标与工具流程，审查、验证和定位阶段分别交接当前检查、仿真或板上调试操作。宿主从子技能的本地任务目录装载具体技能。已知型号时，`fpga_reference` 仍返回器件或系列手册。正式送审只展示该版规格。

`dispatch_existing` 从已有 RTL 源清单建立 debug 或 optimize 步骤。此时可以没有 FPGA 规格，所以在每步的 `support` 中提供同一条件入口。宿主只在该步涉及 FPGA 厂商、EDA 操作或器件资源时装载它，原步骤继续负责交付。首次厂商问答由宿主按总技能入口执行。

`await_confirmation` 表示本版规格已通过校验并生成正文。此时 assign_skills 只分派正文展示，dispatch 跳过本阶段用不到的协议目录查询。起草及返修继续使用适用的总线、模型和过程块协作技能。

若待答的新工程出现根目录 spec.json 或 model.py，dispatch 提示将文件放回登记的标准位置，避免误切换至旧版工程的独立状态目录。

空工程取得设计目标时，dispatch 在 task.json 中记录 scope_questions_pending。工程随后出现草稿也先返回 select_spec_questions；已登记题批则返回相应的等待动作。宿主提交答复并写好草稿后清除待答状态，DSH 还须通过原有会话及批次回执检查。旧快照可从上一次选题报告恢复。首次接手已有草稿时，沿用校验和正式送审路径。

`advance` 在端口核对通过且尚需 TB 或其顶层时，从已解析的 model_top 提取 output/inout 端口，按确认规格中的场景顺序定位本修订生成的 model_cases JSON 文件。调度器向 verify 提供这些输入，供 TB 驱动和采样，无须重读整份 golden 以推断轨迹格式。

规格批次按用户目标保留经去重的题干和选项。dispatch 接受自由输入文本及由“题干、候选答案”组成的参数列表；题干相同而候选不同的同批定义报错。更新候选会更新 DSH 批次标识。advance 将候选同时列入通用宿主提问，原生宿主从批次读取结构化选项。

新设计尚无自维护 HDL、模型或已确认版本时，advance 在创建讨论稿之前调用 normalize_draft 写回可确定的参数名，重新读取规格并绑定新摘要；本次动作报告 parameter_renames。已存在实现或正在提交旧版确认时沿用严格校验，避免单独改写已与实现绑定的规格。

当旧状态已确认的同版规格存在配置参数命名错误时，advance 清除该设计确认状态，返回 draft 及可操作的参数路径，交给 spec 修正后重新展示。

`advance` 为本次规格预览取得一次严格解析后的模块表；接下来用同一份模块校验逐拍场景、生成本修订的文档、枚举规格 Markdown 和生成接口审阅。沿用渲染后的原件摘要检查；校验失败时仍可用宽松解析取得定位信息。

`assign_skills` 在 rtl-implement、edit、format 和人工 review 分派 classify。已有 RTL 的编辑步骤也列入该入口。完整设计运行静态审查后，`advance` 对本次自维护 RTL 的 always.missing_comment 返回 document_always 和原源码位置；供应商 IP 的发现仍留在审查报告中。已完成注释检查的验证回执才可复用。

正式展示时，`advance` 按规格中的模块顺序取修订目录内实际存在的 `<模块>/<模块>_spec.md`，返回 spec_files 和可打开的逐文件链接，并保存相对于工作目录的路径及文件摘要。接收 --confirm 时重新核对本次展示的正文。缺档、异常路径或内容已变时，原展示不能直接获准。

`assign_skills` 在 RTL 实现阶段为明确需要分级打拍的设计列出 pipeline 协作入口。`dispatch_existing` 在 optimize 的 review、edit、verify 三步提供相同的条件入口，分别用于基线路径定位、实施寄存器切分、按约定延迟或事务比对。

DSH 首次设计调度用 --dsh-session 绑定会话。待答规格问题绑定本批随机标识，正式待确认状态绑定会话、当前规格摘要和每次展示的标识；同一版等待时重复调度复用标识。`require_dsh_answer` 检查对应回执的会话、问题标识、版本、肯定答复和调用 ID；来源为 DSH 原生问答工具。续跑复用绑定，变更任务或规格后重新展示。设计验证前先校验场景再渲染波形，重用已加载的模块与已解析轨迹；轨迹编码错误转为 repair_trace，交给 verify 修正 TB 序列化；编译或 DUT 仿真故障继续交给 debug。

规格、生成、编辑进入阶段前，若没有已选协议，dispatch 将目标交给目录匹配协议线索。返回 mentioned、port_prefixes 和独立协议页，显式选择仍记录在 selected。advance 的排版检查读取同版规格的 align_instance_columns。

已有 RTL 的 debug 和 optimize 交接同样声明 workspace 的文件操作装载条件。编辑步骤将 workspace 并入主责和 compact 的必读清单，基线检查、定位、复验等步骤在需要创建或移动文件时加载。

没有规格文件且已有目标时，先返回 select_spec_questions；收到宿主选择的具体问题后返回 await_scope_confirmation。无目标才先询问交付内容。`dispatch` 按当前目标保存 spec_questions，`advance` 将问题逐条编号。已建草稿但仍有待答问题时返回 await_spec_answers；仅修改文件或重复调度都保留问题。收到答复并写入草稿后以 --spec-answered 清除本批；新问题使先前的正式确认重新进入评审。重复调度保持相同的等待动作。`advance` 读取草稿的 implementation_target，检查已选外部工具的位置；仍有缺项时返回 draft、具体问题和 tool_fields。填妥后继续原有规格检查与版本确认。

`advance` 在规格和场景已可展示且波形已渲染时返回 `await_confirmation`、当前版本和确认问题。问题指向按适用性筛选的本版约定和验收示例；确认仍绑定已展示的规格摘要。

`dispatch` 在初始化新设计目录前读取上次任务类型。`dispatch_existing` 在同一工程调度锁内保存选定类型、目标、源顺序、TB、include 和原版现状规格的摘要。首次取得源清单后冻结规格，后续同一任务重用原版并列出变更文件。更换任务目标、类型或源清单时建立相应基线。debug 移交定位、按需修复和复验；optimize 移交基线、候选编辑和等价/指标复测。宿主负责执行和交付，任务交接返回待推进。

规格阶段优先讨论模块接口；可解析的草稿和最终确认请求都携带 interface_review。用户一次确认当前内容摘要即可同时覆盖接口和行为；改动端口或参数会改变规格摘要。

bus_contracts.port_prefixes 将所选协议映射到项目端口标记，供 spec、rtl-implement、verify 等协作环节对齐完整引脚名。

bus_contracts.references 将每个已选协议映射到安装副本中的独立设计页，协作技能可直接读取该端点的端口、有效电平与时序示例。

显式请求的协议与模块 bus_interfaces 一起解析，已选择的具体变体和未收录名称进入 bus_contracts。有接口任务时增列 bus 协作，根据当前阶段给出规格、实现、验证或定位职责；普通非接口设计沿用原路由。

assign_skills 保留原 next_skill，并在所有待处理阶段输出 active_skills。lead 负责阶段结果，support 按各自任务只读核对或准备独立产物。workspace 始终参与未完成的完整任务，并按状态切换为版本、路径、源清单、证据或出版职责。complete 时没有待执行技能。

新设计入口调用 workspace 建立包含 prj 的固定目录、检查实际 RTL/IP/TB 位置并取得规格、模型及源码清单。新工程使用 reports/workflow、docs/spec/revisions 和 model/golden 持久化对应产物；旧根入口继续使用原调度目录。对拍通过先记录 reports/verification.json，再审计逐源码 Markdown 并发布 PDF/DOC。缺文档或转换失败分别返回 write_manuals、export_manuals，两者都保留 design_verified 证据。

仿真阶段失败时使用该阶段的 stderr/stdout 作定位输入。逐拍对比在场景与拍号均一致时提取首个不同的输出，在真实 TB 层次内按 DUT 模块限定候选。检查点顺序或数量不符时保留原轨迹差异，不猜测信号。两条路径将 `diagnosis` 连同原证据交给 debug 子技能。

排版阶段还收集 `region_findings`，把原文件上可疑的标题归属、顺序、空区或跳过的区域检查交给审查者；这些建议不触发自动移动代码。

`dispatch` 以项目设计目录为单位串行推进，写入最近一次的 `last-run.json`，并在正常结束或异常时释放目录锁。`advance` 依据当前规格内容和显式确认记录选择阶段。讨论稿按规格摘要隔离；明确退回后记录被拒版本和问题，同一版不能再次推进。模型成功时写 golden，保存其内容摘要；选择缓存时同时比对规格、模型与 golden 文件。历史文件保留，活动确认决定哪些结果可以使用。

调度器按实际源清单预览排版、静态审查、核对接口、调用验证器，并比较同一场景及拍号的输出。预览有差异时交给 format；保留原布局须提供原因。仿真或检查点失配保留首个反例。`save` 先写同目录临时文件再替换，避免暴露半写入的状态和 golden。人机协作时由总技能执行返回的专项任务，用户确认来自对话。

`advance` 按规格和渲染器摘要定位讨论稿。版式变更、原目录缺失或旧确认没有附件摘要时，重新送审并等待批准。通过仿真后保存输入顺序、文件摘要、golden、顶层、自检标记和实际 DUT 实例。仅为自包含仿真复用这些记录，缺少实例记录的旧报告需重新验收。显式 design-only 请求也重新验收。

advance 在首次阶段读取规格顶层 implementation_target，允许与平台无关的规格省略 kind，由宿主决定是否需咨询用户。assign_skills 对 kind=fpga 的进行中阶段增加器件专项协作，已有总线分工可并存。规格文件参与原有 revision 摘要，因此器件选择变更后旧确认与 golden 自动失配。

TB 编译和展开失败时，verify 仅有 Icarus 编译记录。advance 将阶段记为 elaboration，交 debug 的 diagnose_structure；vvp 启动后遇到运行错误或自检失败，才返回 diagnose_simulation。

dispatch 在同一调度锁内维护 task.json 的目标、范围、协议。每次输出当前计划与宿主交接动作。不同目标的确认状态不可互用；目标冲突或暂停时由总技能处理。RTL 实现或编辑阶段由现有 advance 的证据判断实际推进。

`dispatch` 将相同目标下的补充参数逐项合并到 task.json 的 inputs。只传排版原因时保留源顺序、TB、顶层、搜索目录和标记，切换顶层后清空旧标记。显式重传源码、切换目标或从其他路线转入设计时重新选取整组输入。合并后再次核对实际文件归属。

首次讨论同时询问实现平台与代码注释语言。advance 的阶段回执携带 comment_language；正式确认问题展示实际取值，排版与区域检查复用该规格的标题映射。

按规格、模型、完整依赖摘要复用 golden；未声明依赖每轮执行并按结果内容保留历史。已声明文件在验收与出版前再次核对。draft 带具体字段的修复清单；调度输出区分仿真进程、独立自检和 golden 对拍的功能判定。

`assign_skills` 在实现或编辑 RTL、verify 撰写 Verilog 测试台时直接加入 compact。此分派只取决于当前撰写动作，源码尚未生成时同样成立。

assign_skills 统一生成当前主责与协作行，包括相对 entry 路径，协作项带 when、task 和 handoff_to。无可读接口的初稿跳过模型协作；到展示规格前再核对场景。规格、模型、生成、编辑、排版、验证、故障定位和手册阶段带有 FSM 与 always 条件协作行。仅在当前设计涉及相应结构时执行，交回当前主责。已选协议和 FPGA 平台按阶段添加专项分工。自动静态 review 在 format 写回后运行。

`approve_revision` 通过 默认选否的本机用户窗口（Windows 原生或 Tk）绑定当前摘要，缺少真实交互即停止。`acceptance_examples` 保存原始 model_cases、输入默认值及模块自己的示例；修改后在该 revision 的审阅目录提供 model-cases.diff。批准后才替换 approved-model-cases.json，拒绝保留旧快照。`require_model_approval` 为独立模型和工作流 CLI 检查已确认摘要及批准来源。旧 CLI 仅保存摘要的记录重新送审。等待用户期间再次校验规格和 Markdown，防止批准过期版本。

BLOCK_SKILLS 为生成块、函数和任务提供按构造选择的协作项。assign_skills 和已有设计的修改流程共用这组条件。审查仅对本工程维护的 RTL 汇总缺失说明的位置：只有 always 缺说明时仍返回 document_always；涉及 assign 组或其他构造时返回 document_blocks，并携带逐行规则。

assign_skills 在新写硬件 RTL 与 repair_comb_path 时提供 pipeline 同轮协作。静态审查只有过程路径阻断项时交回 edit，保留 paths 的文件、行号与依赖证据。其他结构错误仍优先诊断。缓存硬件验证结果须有 procedural_paths_checked，旧回执重新审查。

展开成功后，即使保留版式仍按实际源文件检查端口尾注。缺注释和对齐错误归入 document_blocks。复用回执须带新端口检查标记及硬件连续驱动检查标记。

design、debug、optimize 的 last-run.json 同时记录 stage_progress；已有 RTL 的交接也绑定本次 dsh_session，便于进度只进入所属会话。

结构诊断先分流。自维护 RTL 的头注、区域或职责说明不合格时，按 missing_comments 返回文件、规则和行号。已有验证回执须证明 review.comments_passed 为 true 才复用。

编码交回源码时执行 review。已有标题和尾注自动对齐，缺内容直接交 edit。调度器将写回的哈希用于后续对拍与缓存核验。always_advice 保留多目标写入的行号及名称，在简要回执中也可见。

正式送审在 revision 校验后按模块调用 `review_section`。表中使用该模块的条款、接口、明确绑定的模型场景与观察窗口。独立检查点来自实际 outputs；场景说明与未绑定条款分别标明。波形和正文链接在本机使用绝对路径，在 DSH 使用工作区相对路径。生成的同一份 Markdown 进入 question 及 next_action.question。

完整设计预先交付 TB 路径、顶层、说明及成对标记，缺省采用 PASS/FAIL。仿真前核对自维护 TB 的语法与注释。`tb_comments.files` 保存对齐后的文件摘要。指定外部仿真器时交给 `verify_external`，禁止复用 Icarus 的结果。内置仿真先检查自检标记，再由 `trace_binding` 核对打印时同一实例的参数、实际输入和输出。采样问题转 `repair_trace`，此时即使打印值与 golden 相同也不能交付。实际采样一致后才将数值失配送交 debug。

`advance` 复用旧讨论稿时逐项匹配生成时的 `rendered_sha256` 和文件集合，独立于目标与会话。目标发生变化会清空审批状态，但不能将已修改的激励、波形或正文登记为新基准。文件缺失或变化时停止送审，等待恢复或移走整版目录后重新生成。

`finish` 仅复用带有 `dut_samples_checked` 的成功验证。指定综合工具时，仿真结果仍保留在 verification.json，`design_verified` 为假，返回 `synthesize_external` 并交出已验证的源顺序和工程目标。宿主需在实际工具中完成综合、确认指标，随后处理剩余交付。外部仿真与综合同时指定时一并交接。

`check_review_files` 以工程根为基准逐项核对路径、真实文件和 SHA-256。正文存于 `review_hashes`，渲染器列出的 WaveJSON、SVG、场景文件及本轮差异存于 `asset_hashes`。调度续跑、确认窗口返回、独立建模、TB 文件交接和出版前后均复核。发现变化时保留现场。恢复原字节后可继续，移走整版目录则触发重建和重新批准。

`review_section` 以起始拍和实际 samples 长度限制检查点区间。手写样本与场景派生的样本使用同一上界，读图焦点在窗口外时回退到窗口内的首个检查点。

## 模型通过后的精度选择

`dispatch` 将精度操作限制在 design 路线，禁止与规格批准、问答或退回混用。`advance` 在独立模型检查通过且 golden 已保存后、读取 RTL 前发出 await_precision_choice。state.json 中的 precision 保存本次基准摘要、阶段和一次性答复标识。答复只对当前阶段有效。未答不读取候选文件。no 继续当前规格，yes 转交 prepare_precision。已同意的基准变化时重新提问，规格修订、目标或会话改变时沿用既有状态失效机制。

run 从工作流目录的 precision-input-<基准摘要>.json 读取显式范围和误差限，确认输入绑定、无链接和有效样本后才调用搜索。再次核对规格、模型、依赖、golden 和精度输入，原子写出 precision-report-<输入摘要>.json。报告带输入、规格和基准摘要，后续读取校验报告内容。review_precision 等待用户选择，keep 继续使用原模型，采用候选走原有 reopen 与规格批准流程。`assign_skills` 在准备和审阅时分派精度技能，平台与协议约束随原交接保留。

精度 run 先用 load_spec 读取与当前 golden 绑定的规格，按 model_top 选择模块。由该模块提取 output 和 inout 端口，并把独立检查点展开为场景、拍号、输出名三元组集合。search 的两条分析路径共用这一契约。调度器只接收候选轨迹数据，不从配置执行回调。

在 advance.finish 的正式交付路径，publish 发现缺少独立手册或逐源说明时，write_manuals 保留本轮 verification_report 和经确认的 spec_files。assign_skills 将总册写作交给 manual。原有工作区和验证回执检查仍然生效，design-only 路径保持不变。

## 手册阶段复用报告

`advance` 在外部仿真交接、`finish` 在外部综合交接时列出本工程已有的报告候选路径。路径本身不证明验收成功，原有 verify_external、synthesize_external 仍由宿主验收。内置流程通过后向 publish 传递本版确认的规格和源码清单，缺少资料说明时返回 write_manuals。单独补充已有文档时使用 manual 命令，避免为写手册重复调用仿真器。

通过结构与说明检查后，`advance` 用本轮多文件 sources 建立一次只读端口索引，供每个格式化候选复用。差异交给 inspect_format 时，files 是候选目标，format_sources 是解析端口声明所需的完整源码清单。保留既有 keep_layout 处理。

## 代码风格

新设计登记第一批规格问题时，dispatch 在已有问题后加入 STYLE_QUESTION。显式传入 --style 或已有选择时不重复加入。spec_answered 生效时记录 task.json 的 code_style，无选择时取 compact。DSH 会话先由 require_dsh_answer 校验会话、挑战和调用标识，再从同一题批的答案读取选择。正式送审仍要求对应规格摘要和确认回执。

advance 在阶段回执传递 code_style。排版预览和仿真调用身份使用同一值，防止切换风格后复用跳过排版检查的旧回执。选择不改变 Spec JSON 或模型摘要。

## 工作台修订检查

dispatch 与 dispatch_existing 在持有项目 .dispatch-lock 后、更新任务记录与处理 RTL 前检查 pending 项。未解决时直接交回 review_user_edits，原工作流和 last-run.json 不变。检查与审阅两个独立分支同样使用互斥锁，防止批准尚未看过的新内容。审阅后调用者须重新发起原调度。正常验证通过后，mark_verified 只处理已审阅且源码匹配 verified_sources 的记录。

审阅开始、审阅完成和等待回复分别由 --start-review、--ack-edits 配合 --review-file、await_edit_reply 表示。等待答复时停止推进，历史里有待办的平面 RTL 工程在整理工作区前也返回修订。回执绑定本轮令牌，单独提交旧式确认不再足够。
