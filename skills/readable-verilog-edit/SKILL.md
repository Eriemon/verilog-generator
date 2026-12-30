---
name: readable-verilog-edit
description: Use when modifying, repairing or annotating existing Verilog. Start from real source, a requested behavior change, a diagnostic, or a failing waveform.
metadata:
  version: "v1.0.7"
---

# 修改与修复已有 RTL

## 定位和修改

对组合长路径、展开循环和深选择器做分级打拍时，读取[组合长路径流水化](../readable-verilog-pipeline/SKILL.md)。记录原版的采样边沿、已允许的延迟变化，并把数据与控制侧带一起交给验证。

涉及[状态机](../readable-verilog-fsm/SKILL.md)时先记录原转移表和输出拍序；修改[always 块](../readable-verilog-always/SKILL.md)时列出各目标、触发沿和优先级，作为修改前后的比较依据。

1. 核对目标模块、源码编码、模块头、generate 层次、综合属性及上层连接。将故障写成可重放的条件，沿声明、写入、使用点找到首个偏离规格的赋值。
2. 检查位宽、符号、重叠驱动、缺省分支、级间有效位及同拍优先级。例如两个独立 `if` 可能使后一次非阻塞赋值覆盖复位；先确认复位优先，再改为 `if … else if`。
3. 做最小修改。保留原编码、无关分组、过程边界、位置绑定、显式初值和接口时序。不得为消告警翻转极性、拆过程、补零或加寄存器。改变握手或增加延迟时，将反例和拟变更的周期关系交[规格](../readable-verilog-spec/SKILL.md)确认。
4. 改名时列出“旧名 → 功能名 → 驱动与消费依据”。私有信号核对全部引用、层次探针和约束；公开端口/参数还需同步父实例具名关联、工程配置和 TB，保持位置语义。外部拼写已锁定时在边界映射；缺调用点则列出未核实范围。

## 注释和版本

排版沿用已选的 `code_style`，普通单比特信号显式写位宽。仅切换风格时直接使用[格式化脚本](../readable-verilog-format/SKILL.md#风格转换)，不改运算过程。

按[代码分类](../readable-verilog-classify/SKILL.md)整理改动范围内的职责分组，随修改同步核对模块头、区域标题、端口尾注和组说明。每个 always 与其紧邻注释一一对应，说明与修改后的更新条件一致。

- 正文与区域标题沿用 `comment_language`；独立请求未定时确认语言（默认 Chinese）。逐模块核对英中头、实际功能及依赖。保留版权、工具注释和历史；单语或短头按文档任务范围补齐。翻译保留参数值、单位、极性和采样沿。
- 行为变化同步修订相应条件、延迟与范围说明。仅排版、翻译或补注释默认保留版本；兼容修正建议升次版本，接口、外部时序或架构重大变化建议升主版本。确认后两段同改版本、日期、历史。

遇到生成循环或条件展开时读取[`generate` 展开块](../readable-verilog-generate-block/SKILL.md)；声明或修改子程序时按种类读取[function](../readable-verilog-function/SKILL.md)或[task](../readable-verilog-task/SKILL.md)。

## 按任务验收

修改 RTL 前同轮读取[代码压缩](../readable-verilog-compact/SKILL.md)。对本次修改的过程核对各条件分支和循环体的块边界、未命中路径及执行顺序。合并 case 或 if/else 分支时使用[分支化简](../readable-verilog-branch-simplify/SKILL.md)。优化关系判断、相等译码或计数阈值时使用[比较判断优化](../readable-verilog-compare-optimize/SKILL.md)。将原块、候选和等价前提交验证。

- **行为修复**：对最终文件[排版](../readable-verilog-format/SKILL.md)、[审查](../readable-verilog-review/SKILL.md)，将最终源码和原失败激励交[验证](../readable-verilog-verify/SKILL.md)，重放失败及相邻正常情况。给出根因、改动位置、首个差异周期与复验结果。
- **仅注释**：保留原件，只改指定实体的说明，跳过整文件排版。核对宏续行、综合指令、属性和 RTL token，运行 `& $py -m verilog_generator comment-check $original $candidate`。要求 `code_unchanged`、`comments_changed` 同为真；未验证的预处理分支单列。
