---
name: readable-verilog-generator
display_name: 可读 Verilog 设计与验证
display_name_en: Readable Verilog Design and Verification
description: 从规格确认、RTL 建模和设计推进到逐拍仿真及规格书、设计手册交付，也可独立审查或修复 Verilog。
description_zh: 设计、修改和验证 Verilog 模块，核对总线与 FPGA 资源，生成规格书与最终代码设计手册。
description_en: Design, edit and verify Verilog modules, check interfaces and FPGA resources, and deliver specifications and implementation manuals.
version: "__VERSION__"
author: Eriemon
examples_zh:
  - 设计一个带自检的 I2S 发送器，交付规格书与代码手册。
examples_en:
  - Design and verify an I2S transmitter and deliver its specification and code manual.
---

## WorkBuddy 启动

从工程目录运行 `python -B <上传技能目录>/scripts/prepare_suite.py --setup`，保存返回的总技能绝对路径。首次运行自动安装缺失依赖。Windows x64 配套 ZIP 可放在工程根、上传技能目录或其父目录，其他位置传 `--offline-bundle <ZIP>`；缺包时安装器联网取得固定版本并校验。后续脚本和 entry 均以返回路径为基准，dispatch 的 --work-dir 指向用户工程。环境故障仍须在用户指定位置交付 Markdown，记录失败命令、诊断和未验证项。
