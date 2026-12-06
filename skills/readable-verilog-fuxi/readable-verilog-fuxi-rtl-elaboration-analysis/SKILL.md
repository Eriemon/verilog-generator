---
name: readable-verilog-fuxi-rtl-elaboration-analysis
description: Trace the first synthesis or HDL elaboration error to the active source list, failing instance and module definition in Hercules Microelectronics Fuxi.
metadata:
  version: "v1.0.0"
---

# 京微齐力 Fuxi · RTL 展开与绑定诊断

定位 Fuxi 综合阶段的 HDL 语法、顶层、端口与实例展开错误。

## 输入与适用范围

收集目标 HPR、实际顶层、files/file、生成包装和当前综合日志；按工程根目录解析 PRJ_DIR。

## 工程操作

1. 先检查列出的输入是否存在，再按日志确认文件确实读入。对首错核对实例名、参数、正式端口与 IP 的底层依赖。
2. 文件在磁盘但未绑定时，分别查清单、条件宏、器件库或生成步骤。缺少实现输入时先确认前端究竟生成了什么。
3. 使用目标工程验证过的综合入口或 GUI 在副本中复验，保持相同器件和设计根。

## 区分缺件、缺声明和源集错误

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 清单 | 先按 HPR 项目位置还原每个 files/file；核对绝对路径、PRJ_DIR、缺件和未识别的变量。 | 文件系统预检失败时修复输入来源，避免把缺件归因于 HDL 语法。 |
| 层次 | 核对 topModule 是否有对应声明，父实例的具名端口和参数与本轮生成模块是否一致。 | 包装存在而底层原语未绑定时，查器件/工具阶段与库。 |
| 本轮确认 | 用原工程入口在副本重跑相同综合阶段，保留第一条诊断与修正后的读回。 | 通用编译器离线展开只是对照，不能替代 Fuxi 原生日志。 |

### 从第一条独立错误收敛到一处修正

HPR 可打开只能说明入口可读。若重复命名的 PLL 或 IP 包装来自不同目录，按 HPR 读回路径和模块声明查清父实例实际绑定哪一份；把同名源缺失与重复定义作为不同原因。

就地核查命令（先把变量绑定到本次工程的文件或对象；文本命中需回到原生上下文确认）：

```powershell
[xml]$p = Get-Content -Raw -LiteralPath $hprFile
$p.AgateProject.topModule; $p.AgateProject.files.file
```

## 执行入口

- [check_project_inputs.py](scripts/check_project_inputs.py)：只读核对 HPR 目标与所列文件是否存在。
- [index_diagnostics.py](scripts/index_diagnostics.py)：从文本日志提取候选诊断及原行号；输入使用其他字符集时显式指定 --encoding。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_project_inputs.py <工程.hpr>
```

## 验收与停止条件

给出本轮源位置、上层连接、证据与处理结果。第三方工具编译成功不能替代 Fuxi 的阶段复验。

## 本技能示例

用 `$readable-verilog-fuxi-rtl-elaboration-analysis 读取当前 .hpr 工程的展开日志，找到首个无法绑定的实例，核对父实例、定义所在文件和实际参与编译的源。` 调用。具体输入、正反例和复现命令见[定位并复验缺源或错误绑定](examples/workflows.md)。

## 官方文档依据

- [官方资料下载：Fuxi User Guide](https://www.hercules-micro.com/index/index/technology)
- [京微齐力 Fuxi 官方产品说明](https://www.hercules-micro.com/index/index/core?id=12)
