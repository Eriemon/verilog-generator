---
name: readable-verilog-review
description: Use for Verilog review of elaboration, ports, drivers, feedback, incomplete combinational assignments or handshake behavior. Use for explicit FSM, combinational-cone or partition-advice requests.
metadata:
  version: "v1.0.5"
---

# RTL 静态审查

## 取得证据

重复实例报无驱动时，先对照子模块实际赋值、参数及同参数实例，并用最小双实例区分 RTL 缺陷和分析器误报。保留已确认的设计参数、端口位宽和规格；功能修改必须有独立的设计依据。

1. 按工程顺序提供顶层、实际子模块、源文件与 include 目录。运行 `& $py -m verilog_generator review @rtlFiles -I $includeDir`，读取 `findings[].file/line/rule/level/message`。脚本自动对齐已有区域标题和信号尾注；保存优化基线、分析第三方源码或用户要求只读时传 `--check-only`。逐模块检查英中头、区域归属、端口尾注、声明与赋值组、过程和实例说明。自维护 RTL 的注释检查须通过；按行核对用途、单位和极性与实现是否一致。
2. 从用户关注的输出或失败拍反查驱动、使能、时钟与消费端采样。查区域位置时用 `python -m verilog_generator format <文件> --spec <规格.json> --check-regions`。
3. 每条结论列源码位置、触发条件、可观察后果、修复方向。区分脚本发现和人工判断；对有意缩位、未用端口、重复赋值或锁存注明依据。缺少依赖、非法输入策略或时钟关系时标明待核实项。

## 按设计核对

对照[代码分类](../readable-verilog-classify/SKILL.md)核实职责与分组。`always.missing_comment` 给出缺少紧邻独立说明的 always 所在行；人工再核对说明是否正确描述本过程的作用。

保留手写版式时仍逐端口检查同一行的用途尾注及其与区域右端的对齐。检查端口表中每个实际接口的区域标题，并核对握手信号与载荷归属。`parameter.prefix` 标出模块头参数缺少 `C_` 或内部参数误用 `C_` 的声明；改名时核对引用和已有绑定。

常规审查会提示可识别的[状态机](../readable-verilog-fsm/SKILL.md)结构、次态赋值、非法恢复以及[always 块](../readable-verilog-always/SKILL.md)写入多个寄存器的位置。多目标写入属于建议。结合写入依赖决定是否拆分；决定拆时交 edit 局部修改，再用原激励对拍。

- **命名与绑定**：剥离方向和角色标记后应能识别功能。核对协议前缀、域、极性、速率/通道编号；误名给出依据与改名范围。按参数展开实例后，对照 spec、RTL、父实例及波形检查 formal/actual 的方向、位宽、符号、位置和空连接。共享时钟与厂商固定引脚以实际合同为准。
- **驱动与组合逻辑**：`reg.multiple_drivers` 列出驱动者、时钟与重叠位段；检查未驱动、过程赋 net、无消费或参数不生效，单独分析合法三态。`comb.feedback` 给闭环路径；锁存给目标和遗漏条件。核对敏感项、阻塞/非阻塞、覆盖优先级、互斥分支与时钟使能保持。
- **算术与参数**：验算中间位宽、扩展、混合符号、字面量、切片和索引。用最不利合法参数比较终值与寄存器容量，检查终值前后一拍。展开实际功能分支和循环，说明大型动态选择的代价；资源与时序结论需综合/实现证据。
- **时钟、复位与 CDC**：核对真实时钟源、域、误接、组合生成时钟；复位沿、判定、复位值、毛刺、释放和同拍优先级。同步链、握手、异步 FIFO 与器件约束分别取证。
- **状态与事务**：检查 case 标签重叠、常量化、X/Z 被通配隐藏、复位状态可达性、自环、退出与非法恢复。按真实接受事件核对载荷、指针、计数、有效位；检查停顿、清空、复位与新输入竞争。源不可停时追踪前一事务未消费、下一事务已开始时恢复接收的边界。
- **布局与说明**：逐模块对照英中头的名称、功能、版本和依赖；正文、区域标题用已确认的 `comment_language`，术语保留原文。区分输出声明/连线/处理、实例连线/实例，核对组说明、首个实体、参数检查末区及 generate 作用域。对声明、关键赋值、实例、状态和分支检查用途、单位、极性、条件；指出过时或占位注释。机器日志另入报告。

- 已确认的 RTL 缺陷在修复获授权后交[编辑](../readable-verilog-edit/SKILL.md)，附行号、触发条件及影响；驱动来源仍不清楚时交[故障定位](../readable-verilog-debug/SKILL.md)沿父实例追踪。完整设计通过静态审查后，将最终源清单交[验证](../readable-verilog-verify/SKILL.md)编译对拍。

## 专项与退出

查找长组合链时，把连续赋值、wire 声明赋值、always 的 RHS、展开循环依赖及分支优先级关联到同一条寄存器间路径。需要切分时交[流水化专项](../readable-verilog-pipeline/SKILL.md)，附路径起止点、源码或时序报告位置，以及允许调整的周期边界。

- 默认硬件审查从寄存器输入沿单驱动 wire 初始化、assign、完整赋值的组合过程、阻塞赋值、局部函数、动态下标和可确定次数的循环追踪组合依赖。`architecture.procedural_path` 给出源码位置、依赖顺序和端点，需在设计阶段处理；`architecture.loop_parallelism` 单列循环中运行时乘法的复制风险。源码操作数用于筛选，时钟频率、最差裕量和资源用量取综合或布局布线报告。
- 用户明确要求才追加 `--architecture-checks`，检查连续赋值组合锥、运算下界及缺少 ST_* 命名线索的候选 FSM 分工。人工核对编码翻转、状态数、特化循环、寄存器 D 端和跨实例路径；建议改流水级或状态划分时说明延迟与协议影响。拆分只给文字建议。
- 退出码 0 为无阻断发现，1 为有阻断发现，2 为调用或环境错误。`warning`、`review` 结合设计意图判读。
