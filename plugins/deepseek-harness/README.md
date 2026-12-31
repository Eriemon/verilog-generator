# Verilog Generator for DeepSeek Harness

Design, review and verify Verilog-2001 modules in DeepSeek Harness. Check timing diagrams before writing RTL, compare fixed-point formats with an independent model, then deliver the source, verification results and engineering manuals.

[中文项目主页](https://github.com/Eriemon/verilog-generator) · [English guide](https://github.com/Eriemon/verilog-generator/blob/main/README-EN.md)

## v3.8.0 测试版安装

本插件面向 DeepSeek Harness（DSH），随包提供 Verilog 技能、运行时定位工具和规格确认工具。当前包声明的 DSH 版本为 `0.2.2-rc.5`。

```sh
dsh plugin --profile web add dsh-readable-verilog
```

重启对应的 DSH profile。使用 TUI 时，将命令中的 `web` 换成 `tui`。

## 从一个模块开始

在工程目录打开会话，输入以下需求。

```text
/readable-verilog-generator 设计一个 16 位无符号乘加器。
每拍接收一组输入，用两级流水线实现，复位时丢弃在途数据。
先展示接口、运算分解和握手时序，等我确认后再生成 RTL。
```

[总调度器](skills/readable-verilog-generator/SKILL.md)会先确认接口和验收条件。检查完规格书中的时序图和示例后，确认当前版本即可开始建模。

## v3.8.0 测试版主要变化

- [人机原理图交互工作台](skills/readable-verilog-schematic/SKILL.md)在独立的本地网页中显示任务和信号连接，支持编辑 RTL、预览复位配置并保存修改。下次调度时，AI 可读取修订并反馈理由、建议和问题。
- 支持紧凑版与宽松版双向转换，修复短赋值换行，按模块定义补齐实例端口注释。
- 核查已有覆盖率报告，手册按可用资料列出仿真、覆盖率、资源、时序及 Fmax。

## v3.7.0

- **精度分析与量化位宽搜索**（`readable-verilog-precision`）。模型通过后，由你决定是否搜索。定点搜索按合法范围和误差限比较位宽。多级设计可用同一组激励回放候选模型，定位首次超限的场景、拍号和端口。位宽总和用于估算存储需求，实际资源占用以综合结果为准。
- **Spec 设计规格书**。在写 RTL 前核对信号采样条件、计算公式、流水级划分和逐拍行为。
- **Manual 设计与使用手册**。从接线、例化和操作步骤讲到内部控制、数据通路和仿真复现。逐文件维护说明单独交付。
- **DOC 与 PDF**。两册支持封面、可跳转目录、书签、图表、公式及 IEEE 编号引用。

## 使用已有工程

可以直接要求解释模块、审查驱动和位宽、统一代码排版，或根据编译与仿真日志修复错误。涉及 FPGA 器件时，可按厂商查阅原语、IP 配置、工具流程和板级调试说明。

## 演示

下面的 I²S 示例展示安装、规格确认、RTL 生成、498 拍仿真对比和文档交付。

![I²S 发送器设计与验证](assets/readme/i2s-harness-session.gif)

[观看演示视频](https://github.com/Eriemon/verilog-generator#视频演示)

## 运行环境

首次使用时按插件提示检查工程 Python 环境。完整时序图需要 WaveDrom，功能仿真需要 Icarus Verilog 或工程指定的仿真器。Windows 默认使用桌面 Word 导出文档，Linux 使用 Pandoc 和 LibreOffice Writer。厂商软件和许可证按实际任务准备。

[工程与源码](https://github.com/Eriemon/verilog-generator) · [反馈问题](https://github.com/Eriemon/verilog-generator/issues) · [Apache-2.0](LICENSE)
