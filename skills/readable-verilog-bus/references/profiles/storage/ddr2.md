# DDR2 接口设计

## 模块边界

Vivado 2024.1 实际生成示例：Nexys A7-100T，xc7a100tcsg324-1，MIG 7 Series 4.2，MT47H64M16HR-25E。 本页按生成 IP 自身的方向列 formal；板级 FPGA 封装引脚、控制器到应用的用户端口与内部 PHY 端口分别处理。
[Digilent Nexys A7 配置](https://github.com/Digilent/vivado-boards/blob/d8d43ed9f3f7e367ee3de82782ed601d88305677/new/board_files/nexys-a7-100t/D.0/1.3/mig.prj)

## 位宽与参数

AXI 用户口；DQ=16、DQS 对=2、DM=2，板侧 ADDR=13、BA=3；AXI 地址/数据/ID=27/128/4，WSTRB=16。PHY 比 4:1、ECC 禁用。

## 端口与采样

下表逐项来自本配置生成的顶层 Verilog/SystemVerilog 声明。每行列出方向、展开位数及源码行。厂商 formal 原名必须保留；项目外部包装可使用方向与协议前缀，例如板级 DQ 命名为 `io_ddr2_dq`，再显式连接到表内正式端口。

### mig_ddr2：AXI4

来源 `mig_ddr2.v`（SHA-256 `74ded8c925155634610f3a94dc98c4335c55dea27766585f1d347679cdd5eca0`）。wrapper 70 个 formal，`mig_ddr2.veo` 70 个具名连接。 两者端口集合相同。

#### 板级 DRAM

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `ddr2_dq` | inout | 16 | 双向 DDR 数据，按 DQS 分组 | 217 |
| `ddr2_dqs_n` | inout | 2 | 数据选通差分负端 | 220 |
| `ddr2_dqs_p` | inout | 2 | 数据选通差分正端 | 223 |
| `ddr2_addr` | output | 13 | 行/列地址复用 | 229 |
| `ddr2_ba` | output | 3 | bank 地址 | 232 |
| `ddr2_ras_n` | output | 1 | 低有效行地址选通/命令位 | 235 |
| `ddr2_cas_n` | output | 1 | 低有效列地址选通/命令位 | 238 |
| `ddr2_we_n` | output | 1 | 低有效写命令编码位 | 241 |
| `ddr2_ck_p` | output | 1 | 存储器时钟差分正端 | 244 |
| `ddr2_ck_n` | output | 1 | 存储器时钟差分负端 | 247 |
| `ddr2_cke` | output | 1 | 颗粒时钟使能 | 250 |
| `ddr2_cs_n` | output | 1 | 低有效片选 | 253 |
| `ddr2_dm` | output | 2 | 高屏蔽对应写字节 | 256 |
| `ddr2_odt` | output | 1 | 片上终端控制 | 259 |

</div>

#### 时钟、复位与状态

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `sys_clk_i` | input | 1 | 单端系统时钟输入 | 268 |
| `clk_ref_i` | input | 1 | 参考时钟输入；本板 XML 选择 No Buffer | 274 |
| `ui_clk` | output | 1 | 用户侧时钟，由 IP 输出 | 280 |
| `ui_clk_sync_rst` | output | 1 | UI 域高有效同步复位 | 283 |
| `ui_addn_clk_0` | output | 1 | 此配置实际导出的附加 UI 时钟；频率从 IP 设置和时钟报告取得 | 286 |
| `ui_addn_clk_1` | output | 1 | 此配置实际导出的附加 UI 时钟；频率从 IP 设置和时钟报告取得 | 289 |
| `ui_addn_clk_2` | output | 1 | 此配置实际导出的附加 UI 时钟；频率从 IP 设置和时钟报告取得 | 292 |
| `ui_addn_clk_3` | output | 1 | 此配置实际导出的附加 UI 时钟；频率从 IP 设置和时钟报告取得 | 295 |
| `ui_addn_clk_4` | output | 1 | 此配置实际导出的附加 UI 时钟；频率从 IP 设置和时钟报告取得 | 298 |
| `mmcm_locked` | output | 1 | 时钟管理模块锁定 | 301 |
| `aresetn` | input | 1 | AXI 侧低有效复位输入 | 304 |
| `init_calib_complete` | output | 1 | 高表示初始校准完成 | 451 |
| `sys_rst` | input | 1 | 此板 XML 配置 ACTIVE LOW；名称本身不能判定极性 | 454 |

</div>

#### 刷新与维护

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `app_sr_req` | input | 1 | 自刷新请求 | 307 |
| `app_ref_req` | input | 1 | 用户刷新请求 | 310 |
| `app_zq_req` | input | 1 | 用户 ZQ 校准请求 | 313 |
| `app_sr_active` | output | 1 | 自刷新活动状态 | 316 |
| `app_ref_ack` | output | 1 | 用户刷新确认 | 319 |
| `app_zq_ack` | output | 1 | ZQ 请求确认 | 322 |

</div>

#### AXI AW

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `s_axi_awid` | input | 4 | 事务标识；请求与回应按 ID 匹配 | 328 |
| `s_axi_awaddr` | input | 27 | AXI 字节地址 | 331 |
| `s_axi_awlen` | input | 8 | 突发拍数减一 | 334 |
| `s_axi_awsize` | input | 3 | 单拍字节数的 log2 | 337 |
| `s_axi_awburst` | input | 2 | 地址递进方式 | 340 |
| `s_axi_awlock` | input | 1 | 锁定/独占属性，按 IP 支持的能力使用 | 343 |
| `s_axi_awcache` | input | 4 | 事务缓存属性 | 346 |
| `s_axi_awprot` | input | 3 | 保护属性 | 349 |
| `s_axi_awqos` | input | 4 | 服务质量属性 | 352 |
| `s_axi_awvalid` | input | 1 | 本通道有效，高有效；停顿时保持载荷 | 355 |
| `s_axi_awready` | output | 1 | 本通道接收就绪，高有效 | 358 |

</div>

#### AXI W

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `s_axi_wdata` | input | 128 | 当前通道的数据载荷 | 364 |
| `s_axi_wstrb` | input | 16 | 每字节一位，高允许写该字节 | 367 |
| `s_axi_wlast` | input | 1 | 本突发最后数据拍，高有效 | 370 |
| `s_axi_wvalid` | input | 1 | 本通道有效，高有效；停顿时保持载荷 | 373 |
| `s_axi_wready` | output | 1 | 本通道接收就绪，高有效 | 376 |

</div>

#### AXI B

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `s_axi_bready` | input | 1 | 本通道接收就绪，高有效 | 382 |
| `s_axi_bid` | output | 4 | 事务标识；请求与回应按 ID 匹配 | 385 |
| `s_axi_bresp` | output | 2 | 写响应/读响应状态 | 388 |
| `s_axi_bvalid` | output | 1 | 本通道有效，高有效；停顿时保持载荷 | 391 |

</div>

#### AXI AR

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `s_axi_arid` | input | 4 | 事务标识；请求与回应按 ID 匹配 | 397 |
| `s_axi_araddr` | input | 27 | AXI 字节地址 | 400 |
| `s_axi_arlen` | input | 8 | 突发拍数减一 | 403 |
| `s_axi_arsize` | input | 3 | 单拍字节数的 log2 | 406 |
| `s_axi_arburst` | input | 2 | 地址递进方式 | 409 |
| `s_axi_arlock` | input | 1 | 锁定/独占属性，按 IP 支持的能力使用 | 412 |
| `s_axi_arcache` | input | 4 | 事务缓存属性 | 415 |
| `s_axi_arprot` | input | 3 | 保护属性 | 418 |
| `s_axi_arqos` | input | 4 | 服务质量属性 | 421 |
| `s_axi_arvalid` | input | 1 | 本通道有效，高有效；停顿时保持载荷 | 424 |
| `s_axi_arready` | output | 1 | 本通道接收就绪，高有效 | 427 |

</div>

#### AXI R

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `s_axi_rready` | input | 1 | 本通道接收就绪，高有效 | 433 |
| `s_axi_rid` | output | 4 | 事务标识；请求与回应按 ID 匹配 | 436 |
| `s_axi_rdata` | output | 128 | 当前通道的数据载荷 | 439 |
| `s_axi_rresp` | output | 2 | 写响应/读响应状态 | 442 |
| `s_axi_rlast` | output | 1 | 本突发最后数据拍，高有效 | 445 |
| `s_axi_rvalid` | output | 1 | 本通道有效，高有效；停顿时保持载荷 | 448 |

</div>

## 功能实现

确认 sys_clk_i 与 clk_ref_i 的来源。sys_rst 极性由板卡 XML 约束，而 ui_clk_sync_rst 是 UI 域高有效输出。AXI aresetn 是输入；校准完成与 AXI 复位释放是两个条件。地址 AW 与数据 W 可以在不同拍分别接受，B 握手才消费写响应。维护请求按 MIG 配置和 UG586 接入或按文档绑到无请求值。

## 输入组合与预期效果

- 校准未完成时检查客户端按启动契约保持；用带不同高地址位和 bank 的图样读回，分辨地址切片错误与数据 lane 错误。
- AXI 写时仅置 WSTRB 的一位：该字节更新；若转接原生 UI，需要正确转换 mask 极性。通道停顿期间保持有效与载荷，只推进已接受的阶段。
- 重新生成 IP 后重新提取端口；改为多 rank、不同颗粒、ECC/RDIMM、AXI/原生 UI 或不同复位/时钟选项时，以本工程生成物和 XDC 为准。端口清单不能证明布线正确、校准通过或时序收敛。

复查命令：`python -m verilog_generator bus-ports --top <IP模块名> --veo <实例模板.veo> <顶层.v或.sv>`。

控制器端口时序与维护命令见 [AMD UG586](https://docs.amd.com/r/en-US/ug586_7Series_MIS/DDR3-and-DDR2-SDRAM-Memory-Interface-Solution)。DDR2 颗粒不执行 DDR3 的 ZQ 校准命令；本表保留 MIG 共用接口的 app_zq_req/ack，使用方式按该配置的控制器说明。
