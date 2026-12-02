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

从上传技能目录运行 `python -B scripts/prepare_suite.py`，保存返回的总技能绝对路径。以下步骤中的“总技能目录”、脚本和分派的 `entry` 均以该路径为基准；运行 dispatch 时 `--work-dir` 仍指向用户的 RTL 工程。包内各 SKILL.md 可直接跳到关联技能与参考页；运行命令及继续查阅参考页内部链接时使用准备后的原目录。
