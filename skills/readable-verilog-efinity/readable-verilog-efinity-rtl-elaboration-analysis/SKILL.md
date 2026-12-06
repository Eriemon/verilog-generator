---
name: readable-verilog-efinity-rtl-elaboration-analysis
description: Trace the first Efinity map-stage HDL or hierarchy error to the active top, source list, parameters and generated IP files.
metadata:
  version: "v1.0.0"
---

# Efinix Efinity · RTL 展开与绑定诊断

诊断 Efinity map 阶段的 HDL 解析和层次错误，查明实际参与展开的源文件。

## 输入与适用范围

取得本轮工程 XML、设计顶层、包含目录与宏、IP 配置和完整 map 日志。

## 工程操作

1. 按 design_file 展开文件清单与所引用的 .f，核对路径基准和同名模块。对首条错误定位源行、父实例和生成的正式声明。
2. 将 P&R、接口配置及库缺失问题与 HDL 解析错误区分。修正源集时只改证据指向的文件或绑定关系。
3. 在工程根目录以 efx_run.py <工程.xml> --flow map 重跑相同目标；Windows 使用 efx_run.bat。核对退出状态、综合结束记录与新映射产物。

## 从 XML 到活动 filelist 和综合网表

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 工程根 | 先核对 --flow map 使用的 XML、family、device 和 top_module，区分 project name 与 module name。 | 前端选错工程时先定位输入，无需更改 HDL。 |
| 源解析 | 沿 design_file、.f、IP 设置和包装追到声明；把相对工程目录和相对 filelist/脚本目录的路径分别验证。 | 同名叶模块存在多个位置时，以本轮读取记录为准。 |
| 诊断 | 在首个独立解析/绑定问题处检查父实例、参数、宏和端口，再用同一 map 入口重跑。 | 只收到后端找不到 map.v 的消息时，先取生产网表那轮的日志。 |

### 从第一条独立错误收敛到一处修正

若 XML 中能看到源清单却报告缺少模块，展开清单的嵌套路径，以脚本实际工作目录重新解析。依次核对已读源、宏定义、库和生成模型的声明，将第一条未绑定实例定位到父层。

## 执行入口

- [index_diagnostics.py](scripts/index_diagnostics.py)：从文本日志提取候选诊断及原行号；输入使用其他字符集时显式指定 --encoding。

命令形式（以实际工程输入替换占位符）：

```text
efx_run.py <工程.xml> --flow map
```

## 验收与停止条件

报告失败阶段、首个独立错误及级联影响。日志索引成功或其他仿真器可编译只证明相应检查。

## 本技能示例

用 `$readable-verilog-efinity-rtl-elaboration-analysis 读取当前 Efinity 项目 XML的展开日志，找到首个无法绑定的实例，核对父实例、定义所在文件和实际参与编译的源。` 调用。具体输入、正反例和复现命令见[定位并复验缺源或错误绑定](examples/workflows.md)。

## 官方文档依据

- [Efinity CLI 用户指南](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-CLI)
- [Efinity Synthesis User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH)
