---
name: readable-verilog-pds-rtl-elaboration-analysis
description: Use when Pango PDS Compile reports unresolved modules, duplicate declarations, parameter errors, or port mismatches and the diagnostic must be traced to the actual source and parent instance.
metadata:
  version: "v1.0.0"
---

# 紫光同创 PDS · RTL 展开与绑定诊断

根据 PDS Compile 的原始诊断追查语法、参数、源集与模块绑定错误。

## 输入与适用范围

优先读取已有 Compile 日志和实际生成顶层；若只有工程，在工程副本用 pds_shell 的 compile 阶段取得本轮记录。

## 工程操作

1. 按严重度索引诊断，保存第一条独立错误之前与之后的上下文。对于重复或未定义模块，核对当前设计文件、IDF 生成源、头文件与包含目录。
2. 打开真实实例和声明，逐项对比参数覆盖、端口方向/宽度、路径及库。证据不足时说明缺件而非猜测修复。
3. 在相同目标、源顺序和工作目录重跑；明确完成行、工具错误和日志截断分别对应哪种结果。

## 将 PDS Compile 消息映射回活动工程

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 第一条错误 | 记录 Compile 原文、阶段完成标记和出错源码行。保留该行附近的参数覆盖、宏、实例及正式声明。 | 只有日志末尾提示实现失败时，向前找最早独立诊断，不先修下游错误。 |
| 源集归属 | 从 .pds 的设计文件、IP 项以及 IDF 生成清单追到路径与 include；区分父层预期实体和误加的例化模板。 | 普通文本检索命中模块名不等于它在本库被编译。 |
| 对照复验 | 只改变证据指向的一项，再重跑相同器件与顶层；保留旧/新日志和其对应输入。 | 有明确错误优先于完成消息；没有完整结束记录时返回 incomplete。 |

### 从第一条独立错误收敛到一处修正

若综合报告称实例未定义，比较 PDS 当前设计根、加入工程的文件和原生编译日志中的读取顺序。父模块存在而子模块缺源时，只补该定义并重跑同一步，确认原错误消除，再看后续独立错误。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
Select-String -LiteralPath $compileLog -Pattern '^\s*E:|\bERROR\b|Process "Compile" done' -Context 2,3
```

## 执行入口

- [analyze_compile.py](scripts/analyze_compile.py)：读取本轮 Compile 日志，区分 compiled、failed 及 incomplete。

命令形式（以实际工程输入替换占位符）：

```text
pds_shell -project <工程.pds> -run compile
```

## 验收与停止条件

交付问题到源行、父实例及根因的对应表，标出是否已复验以及剩余独立诊断。

## 本技能示例

用 `$readable-verilog-pds-rtl-elaboration-analysis 读取当前 .pds 工程的展开日志，找到首个无法绑定的实例，核对父实例、定义所在文件和实际参与编译的源。` 调用。具体输入、正反例和复现命令见[定位并复验缺源或错误绑定](examples/workflows.md)。

## 官方文档依据

- [HMIC_S IP 用户指南，表 2-5](https://www.pangomicro.com/en/uploads/17503246_1729499157.pdf#page=25)
- [PDS 官方软件及随附手册入口](https://www.pangomicro.com/resources/software/pds/)
