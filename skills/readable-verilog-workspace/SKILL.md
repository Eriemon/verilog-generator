---
name: readable-verilog-workspace
description: Initialize and inspect the fixed RTL project layout, place design inputs and generated artifacts, and map source files to per-file manuals. Use when starting a project or resolving a misplaced file.
---

# 管理 RTL 工程工作区

总技能启动完整设计时调用本技能。传入实际工程根，运行 `python -m verilog_generator workspace --work-dir <工程根> --init`。再次运行可补齐目录。省略 `--init` 只检查。已有文件遇到冲突时报告原位置和建议位置，由用户或项目负责人决定迁移。

| 目录 | 固定用途 |
|---|---|
| `rtl/` | 自研 DUT 和设计头文件，可按子系统分目录。FPGA、ASIC 放可综合 RTL；纯仿真工程放受测 Verilog 行为模块，独立 Python 参考模型归 model/，激励归 tb/。 |
| `sim/` | 仿真源清单、仿真器专用配置和 .do/Tcl 命令文件。编译缓存入 `sim/build/`，单次运行的临时波形入 `sim/runs/`。 |
| `ip/` | IP 配置、包装器、必要模型与设计约束。记录供应商、版本、接口与再生成条件。 |
| `tools/` | 可重复使用的 Python 或原生工具；工程调用入口归 scripts/。 |
| `scripts/` | BAT/CMD、PowerShell、Shell 等构建、仿真及交付脚本。可按用途分子目录，说明镜像到 docs/scripts/。供应商原装 IP 脚本可随 IP 保持原结构。 |
| `spec/` | 最新正式规格三件套 spec.md、spec.doc、spec.pdf，随附 media/ 供离线读取波形资源。确认版输入和讨论稿保存在 docs/spec/，手册归档继续保存在 docs/release/。 |
| `docs/` | `docs/spec/spec.json` 为规格入口，`docs/spec/revisions/` 存讨论稿及波形。源文件说明镜像源路径；`docs/release/` 存最终两册及逐文件交付。 |
| `model/` | `model/model.py` 为独立参考模型入口，`model/golden/` 存绑定规格和模型版本的 golden。 |
| `tb/` | 自检 testbench、激励、监视器、断言与测试专用辅助源码。 |
| `reports/` | 验证证据、综合/时序报告与故障定位结果。`reports/workflow/` 保存调度状态，`reports/verification.json` 保存对拍通过记录，`reports/delivery.json` 指向最近成功出版的版本。 |

每份工程维护的代码对应 `docs/<完整源码相对路径>.md`，例如 `tools/build.tcl → docs/tools/build.tcl.md`。按清单核对 RTL、模型、TB、配置与工具的归属。外部库只读，记录版本和接口；工具生成的缓存不冒充项目源码。兼容旧工程根的 spec.json 和 model.py，发现两套入口同时存在时先澄清。
