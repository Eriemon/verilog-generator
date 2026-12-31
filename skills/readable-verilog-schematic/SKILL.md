---
name: readable-verilog-schematic
description: Monitor RTL generation and dispatch progress or inspect a local Verilog project as an interactive source-level schematic. Use for module hierarchy, instance parameter previews and explicit RTL parameter saves, scoped signal renames, comments, always and assign edits, revision handoff and layout editing.
metadata:
  version: "v1.0.0"
---

# 真实 RTL 原理图

仅在用户要求浏览原理图或跟踪设计进度时启动。工作区就绪即可启动，允许尚未生成 RTL。读取当前工程，不执行 RTL、综合脚本或仿真。区分设计顶层和测试台。

1. 核对工程根、设计顶层与源清单。按[解析与边界](references/rtl-extraction.md)确认实例、参数、位段及未解析项。
2. 使用套件环境运行 `python -m verilog_generator schematic --work-dir <工程根> --top <设计顶层>`。可重复传 `--source` 和 `-I`。默认由系统选择本地端口。将实际打印的本机地址交给用户。
3. 按[交互](references/interaction.md)双击配置参数，右键进入内部。在属性区对照 RTL 文件与行号。预览不改文件。用户明确保存后校验完整设计并写回源码。支持参数、内部信号、注释、逻辑块和 RTL 源码页编辑。复位配置按定义覆盖，先查看受影响实例及接线 Diff。锁定项查看绑定来源。
4. 按[布局](references/layout.md)区分自动排列和手动位置。“保存布局”只写布局。每 5 秒检查源码，增量更新当前图。解析失败保留上次有效图。任务栏按调度记录更新，没有记录时仅报告解析统计。
5. 验收时核对至少一条实例连接和一个过程的驱动与读取。仅声明源级依赖关系，不据此推断时序收敛、网表等价或板级行为。用户需要继续浏览时保留服务，关闭时在启动终端按 Ctrl+C。

6. 写入前后按[修订交接](references/interaction.md#修订交接)检查用户修改。当前工作台只与本地调度交接，不自行调用模型。
