# Altera 厂商技能

按操作选取本地 QuartusIQ 技能。工具调用遵循该技能说明和当前 Quartus 版本。

## Quartus Prime / QuartusIQ

| 当前操作 | 技能名 |
|---|---|
| 查询编译、适配、时序、工程信息和厂商文档的 MCP 工具 | `quartus-mcp` |
| 管理工程的 Git 源文件和生成物 | `altera-git` |
| 脚本化配置并生成 IP | `altera-ip-cli` |
| 创建、连接、验证 VDS 系统 | `vds-tcl` |
| 把 RTL 作为组件导入 VDS | `vds-rtl-import` |
| 面向 Hyper-Retimer 优化 RTL | `hyperflex-design` |
| 使用 Agilex 5 Modular 开发套件 | `agilex5-modular-dev-kit` |
| 使用 Agilex 3 C-Series 开发套件 | `agilex3-c-series-dev-kit` |
| 添加 Signal Tap | `quartus-add-signal-tap` |
| 用 System Console 通过 JTAG-to-Avalon 测板 | `system-console` |
| 调试 GTS Ethernet Hard IP | `gts-ethernet-bringup` |

## Platform Designer 迁移到 VDS

| 当前操作 | 技能名 |
|---|---|
| 提取原工程 Tcl 清单 | `quartus-platform-designer-tcl-inventory` |
| 匹配目标 IP | `quartus-ip-catalog-equivalence-mapper` |
| 按映射生成 VDS Tcl | `quartus-mapping-to-vds-tcl` |
| 汇总迁移差异与人工核对项 | `quartus-migration-md-report` |

仅当所需 QuartusIQ 技能本地缺失时，向用户提供 [Altera QuartusIQ Skills 安装说明](https://docs.altera.com/r/docs/m530666/current/altera-quartusiq-expert-companion-user-guide/quartusiq-skills?contentId=A8h8yifuIn08fwPPpioz7w)，并且询问用户是否需要安装。
