# 安装回归

源码分组与 VENDOR_GROUPS 的独立成员集合逐个比对，并验证 README 路由对应同一目录。

源码回执测试同时切换 SKILL.md 和原生 IPC 教学配置的换行，再从相同校验清单安装。内容变更仍须被拒绝。

安装布局回归同时核对 Lattice、Libero 和 Fuxi 的索引及独立成员。厂商 README 随源码分发，平台安装的是每个专题的完整目录。

独立目录回归检查 PDS、TD、Gowin、eLinx、Efinity、Lattice、Libero 和 Fuxi 分组中只有 README 和相应子目录。每个子技能均单独登记，名称与自身 frontmatter 一致，父目录不注册为技能。

复制安装目录时也检查 classify 的技能名和相对链接，确保分类入口可从安装副本独立读取。

独立复制技能目录的回归将 pipeline 列入优化专项，核对注册、入口名及相对链接。

`test_standard_release_carries_wheels_once` 同时检查默认包目录和文件回执，防止本地 WorkBuddy 市场元数据进入发布 ZIP。

环境修复用例在交互安装中捕获英文提示 `Repair the shared environment`，并检查拒绝修复后仍报告缺失依赖和失败状态。

安装副本的导入测试也核对接口查询来自 bus 专项自己的脚本目录。

独立导入检查同时核对工程目录管理与手册发布来自各自的已安装专项目录。

安装副本的独立导入检查包含 debug 子技能，核对实际加载的定位实现属于该子技能的 scripts 目录。

`test_menu_selects_only_the_requested_platform` 在临时用户根模拟终端选择。空输入和越界编号后只剩原发布包，选择 DeepSeek 后核对唯一新增的平台目录及其中按清单安装的技能，并确认拒绝创建环境后没有 .venv。

`test_environment_prompt_uses_installed_target` 在自定义总技能目录模拟确认和配置失败，核对初始化脚本的路径、.venv 路径、非零退出码及已安装文件的保留。

`test_skill_directories_carry_runtime_without_installer` 只拷贝清单中的技能目录，从仓库之外的临时路径启动 Python，核对 FSM 和 always 入口与相对链接，逐个核对生成、编辑、排版、审查、验证模块的真实加载位置，并在副本中执行 review。

`test_mid_install_restores_all_members` 在替换第三个技能时注入失败，验证先前移动的各成员和总技能自己的 .venv 均恢复。

`test_install_update_and_receipt` 在临时目录生成载荷；校验 dry-run 无写入、清单中的同级入口、升级时保留用户笔记、从安装副本审查源码和篡改回执拒绝。

`test_arbitrary_package_and_main_target_directory` 用任意中文及空格路径验证同级源和安装目标、dry-run、实际落盘及专项导入。`test_two_members_cannot_share_one_target` 检查两个不同技能映射到同一目录的冲突。

`test_standard_release_carries_wheels_once` 核对发布包只有一份 wheel、一份回执和一个 BAT 入口，并验证篡改依赖后安装器拒绝该包。

FPGA 成员提供参考文档。测试解析其入口的相对链接，在临时安装布局内逐一定位资源页。

单语句紧凑写法、分支化简与比较判断优化以 SKILL.md 提供规则。复制技能目录后，测试核对这些入口的名称及其跨技能链接，覆盖脱离仓库后的独立布局。

标准发行包测试还核对 UART 参考位于总线技能的 references/profiles/serial/，并确认其脚本目录中没有第二份资料树。

标准发行包测试读取包内 VERSION，核对发布回执、Python 项目版本、CITATION.cff、中文 README.md 和英文 README-EN.md 的版本徽标和 BibTeX 引用；失败时指明元数据所在文件。

在临时平台安装套件并建立空虚拟环境后，分别用 JSON 和交互模式重装。两者都须报告每个缺失的锁定依赖；用户拒绝修复时退出 1。

测试环境修复提示时隔离独立的文档依赖检查，单独验证 Python 环境初始化调用。

源码收据回归覆盖 checkout 中存在开发文件、文本改为 CRLF、真实安装后的载荷归属，以及改动受管文件内容后拒绝安装。

技能目录独立使用的回归将生成块、函数、任务作为纯 Markdown 成员检查入口名称，并通过现有成员清单与其他技能一同安装。
# 安装版注释检查

直接复制技能目录后，以仓库内已完整注释的 `axis_packet_meter.v` 验证默认 review 成功。另一用例更新安装后输入缺少模块头的 capture 模块，断言结构检查通过、注释检查失败，并由命令行返回 1。

升级用例从旧 RTL 实现目录读取用户文件，核对新入口名称及旧目录消失；注入后续成员发布失败时，验证回滚到原目录名。

升级回归分别构造有回执与手工复制的旧目录，给旧技能、generate-block、总调度器及 FPGA 技能写入内容不同的同名用户文件。在旧技能已迁移后的 FPGA 备份处注入拒绝访问，比较全部文件字节及原目录名，再重试并核对自定义文件、.venv 和受管回执。负例覆盖前缀相似、正文伪造 name、缺少工作流文件、无效回执及新旧目录并存。

Windows 文件占用回归在真实读句柄保持打开时走 install。锁定内容不变的 FPGA 参考页时，检查目录身份、文件时间戳、用户文件和 .venv，逐项核对新回执。锁定需要更新的安装回执时，核对失败指向实际路径并还原先前已写入的文件；另在后续成员发布时注入错误，核对已完成的逐文件更新和新增目录也全部撤销。

test_skill_directories_carry_runtime_without_installer 在复制的独立套件目录导入 precision.search，核对实际模块路径属于同级 readable-verilog-precision/scripts，防止误用机器已安装版本。
