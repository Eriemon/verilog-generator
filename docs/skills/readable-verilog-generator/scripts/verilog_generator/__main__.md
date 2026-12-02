# 命令入口

`bus` 无参数列出协议，重复传 `--protocol` 查询多个端点。dispatch 接受同名选项，在尚未形成规格时即可协作；后续从模块 bus_interfaces 读取。未收录协议返回待补的规范名称。

`workspace --work-dir` 检查目录与源清单，`--init` 初始化或补齐。 `manual --work-dir` 返回逐文件说明清单，`--export --spec-md` 消费一份或多份确认稿，输出规格册、实现册和逐文件 DOC/PDF。完整 dispatch 只在对拍与手册交付都通过时返回 complete。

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
