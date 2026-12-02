# 总技能调度实现

DSH 首次设计调度用 --dsh-session 绑定会话。待答规格问题绑定本批随机标识，正式待确认状态绑定会话、当前规格摘要和每次展示的标识；同一版等待时重复调度复用标识。`require_dsh_answer` 检查对应回执的会话、问题标识、版本、肯定答复和调用 ID；来源为 DSH 原生问答工具。续跑复用绑定，变更任务或规格后重新展示。设计验证前先校验场景再渲染波形，重用已加载的模块与已解析轨迹；轨迹编码错误转为 repair_trace，交给 verify 修正 TB 序列化；编译或 DUT 仿真故障继续交给 debug。

规格、生成、编辑进入阶段前，若没有已选协议，dispatch 将目标交给目录匹配协议线索。返回 mentioned、port_prefixes 和独立协议页，显式选择仍记录在 selected。advance 的排版检查读取同版规格的 align_instance_columns。

已有 RTL 的 debug 和 optimize 交接同样声明 workspace 的文件操作装载条件。编辑步骤将 workspace 并入主责和 compact 的必读清单，基线检查、定位、复验等步骤在需要创建或移动文件时加载。

没有规格文件且已有目标时，先返回 select_spec_questions；收到宿主选择的具体问题后返回 await_scope_confirmation。无目标才先询问交付内容。`dispatch` 按当前目标保存 spec_questions，`advance` 将问题逐条编号。已建草稿但仍有待答问题时返回 await_spec_answers；仅修改文件或重复调度都保留问题。收到答复并写入草稿后以 --spec-answered 清除本批；新问题使先前的正式确认重新进入评审。重复调度保持相同的等待动作。`advance` 读取草稿的 implementation_target，检查已选外部工具的位置；仍有缺项时返回 draft、具体问题和 tool_fields。填妥后继续原有规格检查与版本确认。

`advance` 在规格和场景已可展示且波形已渲染时返回 `await_confirmation`、当前版本和确认问题。问题指向按适用性筛选的本版约定和验收示例；确认仍绑定已展示的规格摘要。

`dispatch` 在初始化新设计目录前读取上次任务类型。`dispatch_existing` 在同一工程调度锁内保存选定类型、目标、源顺序、TB、include 和原版现状规格的摘要。首次取得源清单后冻结规格，后续同一任务重用原版并列出变更文件。更换任务目标、类型或源清单时建立相应基线。debug 移交定位、按需修复和复验；optimize 移交基线、候选编辑和等价/指标复测。宿主负责执行和交付，任务交接返回待推进。

规格阶段优先讨论模块接口；可解析的草稿和最终确认请求都携带 interface_review。用户一次确认当前内容摘要即可同时覆盖接口和行为；改动端口或参数会改变规格摘要。

bus_contracts.port_prefixes 将所选协议映射到项目端口标记，供 spec、generate、verify 等协作环节对齐完整引脚名。

bus_contracts.references 将每个已选协议映射到安装副本中的独立设计页，协作技能可直接读取该端点的端口、有效电平与时序示例。

显式请求的协议与模块 bus_interfaces 一起解析，已选择的具体变体和未收录名称进入 bus_contracts。有接口任务时增列 bus 协作，根据当前阶段给出规格、实现、验证或定位职责；普通非接口设计沿用原路由。

assign_skills 保留原 next_skill，并在所有待处理阶段输出 active_skills。lead 负责阶段结果，support 按各自任务只读核对或准备独立产物。workspace 始终参与未完成的完整任务，并按状态切换为版本、路径、源清单、证据或出版职责。complete 时没有待执行技能。

新设计入口调用 workspace 建立包含 prj 的固定目录、检查实际 RTL/IP/TB 位置并取得规格、模型及源码清单。新工程使用 reports/workflow、docs/spec/revisions 和 model/golden 持久化对应产物；旧根入口继续使用原调度目录。对拍通过先记录 reports/verification.json，再审计逐源码 Markdown 并发布 PDF/DOC。缺文档或转换失败分别返回 write_manuals、export_manuals，两者都保留 design_verified 证据。

仿真阶段失败时使用该阶段的 stderr/stdout 作定位输入。逐拍对比在场景与拍号均一致时提取首个不同的输出，在真实 TB 层次内按 DUT 模块限定候选。检查点顺序或数量不符时保留原轨迹差异，不猜测信号。两条路径将 `diagnosis` 连同原证据交给 debug 子技能。

排版阶段还收集 `region_findings`，把原文件上可疑的标题归属、顺序、空区或跳过的区域检查交给审查者；这些建议不触发自动移动代码。

`dispatch` 以项目设计目录为单位串行推进，写入最近一次的 `last-run.json`，并在正常结束或异常时释放目录锁。`advance` 依据当前规格内容和显式确认记录选择阶段。讨论稿按规格摘要隔离；明确退回后记录被拒版本和问题，同一版不能再次推进。模型成功时写 golden，保存其内容摘要；选择缓存时同时比对规格、模型与 golden 文件。历史文件保留，活动确认决定哪些结果可以使用。

调度器按实际源清单预览排版、静态审查、核对接口、调用验证器，并比较同一场景及拍号的输出。预览有差异时交给 format；保留原布局须提供原因。仿真或检查点失配保留首个反例。`save` 先写同目录临时文件再替换，避免暴露半写入的状态和 golden。人机协作时由总技能执行返回的专项任务，用户确认来自对话。

`advance` 按规格及规格渲染器摘要定位讨论稿，版式更新后可为同一已确认规格重建展示文档。通过仿真后记录输入顺序、文件与 golden 摘要、顶层和自检标记，并在状态中保存完整回执摘要。出版重试逐项匹配这些证据，仅对自包含的 RTL/TB 复用。含 include 路径、外部文件访问或未识别系统任务时重新执行。内部 `finish` 根据请求交付设计验收或核对并出版手册；显式 design-only 请求会重新验收。

advance 在首次阶段读取规格顶层 implementation_target，允许与平台无关的规格省略 kind，由宿主决定是否需咨询用户。assign_skills 对 kind=fpga 的进行中阶段增加器件专项协作，已有总线分工可并存。规格文件参与原有 revision 摘要，因此器件选择变更后旧确认与 golden 自动失配。

TB 编译和展开失败时，verify 仅有 Icarus 编译记录。advance 将阶段记为 elaboration，交 debug 的 diagnose_structure；vvp 启动后遇到运行错误或自检失败，才返回 diagnose_simulation。

dispatch 在同一调度锁内维护 task.json 的目标、范围、协议。每次输出当前计划与宿主交接动作。不同目标的确认状态不可互用；目标冲突或暂停时由总技能处理。生成或编辑阶段由现有 advance 的证据判断实际推进。

task.json 的 inputs 记录最近一次显式调用的有序源码、TB、顶层、include、排版说明与标记。省略整组参数可恢复，重新核对实际文件归属；任意显式输入表示替换整组。

首次讨论同时询问实现平台与代码注释语言。advance 的阶段回执携带 comment_language；正式确认问题展示实际取值，排版与区域检查复用该规格的标题映射。

按规格、模型、完整依赖摘要复用 golden；未声明依赖每轮执行并按结果内容保留历史。已声明文件在验收与出版前再次核对。draft 带具体字段的修复清单；调度输出区分仿真进程、独立自检和 golden 对拍的功能判定。

`assign_skills` 在生成或编辑 RTL、verify 撰写 Verilog 测试台时直接加入 compact。此分派只取决于当前撰写动作，源码尚未生成时同样成立。

assign_skills 统一生成当前主责与协作行，包括相对 entry 路径，协作项带 when、task 和 handoff_to。无可读接口的初稿跳过模型协作；到展示规格前再核对场景。规格、模型、生成、编辑、排版、验证、故障定位和手册阶段带有 FSM 与 always 条件协作行。仅在当前设计涉及相应结构时执行，交回当前主责。已选协议和 FPGA 平台按阶段添加专项分工。自动静态 review 在 format 写回后运行。
