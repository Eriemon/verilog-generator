# DDR4 接口设计

## 模块边界

Vivado 2024.1 实际生成示例：Kintex UltraScale xcku040-ffva1156-2-e，DDR4 v2.2，MT40A512M8RH-075E，component、x8、4:1、DM_NO_DBI、ECC 关闭。 本页按生成 IP 自身的方向列 formal；板级 FPGA 封装引脚、控制器到应用的用户端口与内部 PHY 端口分别处理。
[AMD PG150 原生用户接口](https://docs.amd.com/r/en-US/mig/User-Interface)

## 位宽与参数

原生 UI 使用该 IP 默认配置；AXI 版本仅将 CONFIG.C0.DDR4_AxiSelection 设为 true。两版板侧 DQ=8、DQS_t/c 各 1、DM/DBI=1、ADR=17、BA=2、BG=2；UI 数据=64、AXI 数据=64、WSTRB=8、AXI ID=4。

## 端口与采样

下表逐项来自本配置生成的顶层 Verilog/SystemVerilog 声明。每行列出方向、展开位数及源码行。厂商 formal 原名必须保留；项目外部包装可使用方向与协议前缀，例如板级 DQ 命名为 `io_ddr4_dq`，再显式连接到表内正式端口。

### ddr4_user：原生 UI

来源 `ddr4_user.sv`（SHA-256 `882a9a2986f8d1c927eef6c6bb914ccc031a78ff69e6447e0a74304c055258e6`）。wrapper 35 个 formal，`ddr4_user.veo` 35 个具名连接。 两者端口集合相同。

#### 板级 DRAM

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `c0_ddr4_act_n` | output | 1 | 低有效 ACT 命令 | 79 |
| `c0_ddr4_adr` | output | 17 | 地址及复用命令位，由 DDR4 控制器驱动 | 80 |
| `c0_ddr4_ba` | output | 2 | bank 地址 | 81 |
| `c0_ddr4_bg` | output | 2 | bank group 地址 | 82 |
| `c0_ddr4_cke` | output | 1 | 颗粒时钟使能 | 83 |
| `c0_ddr4_odt` | output | 1 | 片上终端控制 | 84 |
| `c0_ddr4_cs_n` | output | 1 | 低有效片选 | 85 |
| `c0_ddr4_ck_t` | output | 1 | 存储器时钟真端 | 86 |
| `c0_ddr4_ck_c` | output | 1 | 存储器时钟互补端 | 87 |
| `c0_ddr4_reset_n` | output | 1 | 颗粒侧低有效复位 | 88 |
| `c0_ddr4_dm_dbi_n` | inout | 1 | 物理复用 DM_n/DBI_n，本配置按 DM_NO_DBI 解释 | 89 |
| `c0_ddr4_dq` | inout | 8 | 双向 DDR 数据，按 DQS 分组 | 90 |
| `c0_ddr4_dqs_c` | inout | 1 | 数据选通差分互补端 | 91 |
| `c0_ddr4_dqs_t` | inout | 1 | 数据选通差分真端 | 92 |

</div>

#### 时钟、复位与状态

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `sys_rst` | input | 1 | 控制器系统复位，高有效 | 74 |
| `c0_sys_clk_p` | input | 1 | 差分系统时钟正端 | 76 |
| `c0_sys_clk_n` | input | 1 | 差分系统时钟负端 | 77 |
| `c0_init_calib_complete` | output | 1 | 高表示初始校准完成 | 94 |
| `c0_ddr4_ui_clk` | output | 1 | 用户侧时钟，由 IP 输出 | 95 |
| `c0_ddr4_ui_clk_sync_rst` | output | 1 | UI 域高有效同步复位 | 96 |
| `dbg_clk` | output | 1 | 调试采样时钟 | 97 |
| `dbg_bus` | output | 512 | 内部调试观测总线 | 115 |

</div>

#### 原生 UI

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `c0_ddr4_app_addr` | input | 29 | 原生命令地址；映射按控制器配置 | 100 |
| `c0_ddr4_app_cmd` | input | 3 | 命令编码；常用写 000、读 001 | 101 |
| `c0_ddr4_app_en` | input | 1 | 命令有效，与 app_rdy 同高时接受 | 102 |
| `c0_ddr4_app_hi_pri` | input | 1 | 原生命令优先级输入，按仲裁设置使用 | 103 |
| `c0_ddr4_app_wdf_data` | input | 64 | 写数据 | 104 |
| `c0_ddr4_app_wdf_end` | input | 1 | 写突发的数据结束标志 | 105 |
| `c0_ddr4_app_wdf_mask` | input | 8 | 每字节一位，高屏蔽；与 AXI WSTRB 极性相反 | 106 |
| `c0_ddr4_app_wdf_wren` | input | 1 | 写数据有效；与 wdf_rdy 同高时接受 | 107 |
| `c0_ddr4_app_rd_data` | output | 64 | 读返回数据 | 109 |
| `c0_ddr4_app_rd_data_end` | output | 1 | 当前读突发的返回末拍 | 110 |
| `c0_ddr4_app_rd_data_valid` | output | 1 | 读返回有效，无原生 read-ready 端口 | 111 |
| `c0_ddr4_app_rdy` | output | 1 | 命令就绪 | 112 |
| `c0_ddr4_app_wdf_rdy` | output | 1 | 写数据通路就绪 | 113 |

</div>

### ddr4_axi：AXI4

来源 `ddr4_axi.sv`（SHA-256 `29059d2ee588a1975b0a20e96c62ea1463f2a55955392c73baca7071b0d79640`）。wrapper 60 个 formal，`ddr4_axi.veo` 60 个具名连接。 两者端口集合相同。

#### 板级 DRAM

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `c0_ddr4_act_n` | output | 1 | 低有效 ACT 命令 | 79 |
| `c0_ddr4_adr` | output | 17 | 地址及复用命令位，由 DDR4 控制器驱动 | 80 |
| `c0_ddr4_ba` | output | 2 | bank 地址 | 81 |
| `c0_ddr4_bg` | output | 2 | bank group 地址 | 82 |
| `c0_ddr4_cke` | output | 1 | 颗粒时钟使能 | 83 |
| `c0_ddr4_odt` | output | 1 | 片上终端控制 | 84 |
| `c0_ddr4_cs_n` | output | 1 | 低有效片选 | 85 |
| `c0_ddr4_ck_t` | output | 1 | 存储器时钟真端 | 86 |
| `c0_ddr4_ck_c` | output | 1 | 存储器时钟互补端 | 87 |
| `c0_ddr4_reset_n` | output | 1 | 颗粒侧低有效复位 | 88 |
| `c0_ddr4_dm_dbi_n` | inout | 1 | 物理复用 DM_n/DBI_n，本配置按 DM_NO_DBI 解释 | 89 |
| `c0_ddr4_dq` | inout | 8 | 双向 DDR 数据，按 DQS 分组 | 90 |
| `c0_ddr4_dqs_c` | inout | 1 | 数据选通差分互补端 | 91 |
| `c0_ddr4_dqs_t` | inout | 1 | 数据选通差分真端 | 92 |

</div>

#### 时钟、复位与状态

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `sys_rst` | input | 1 | 控制器系统复位，高有效 | 74 |
| `c0_sys_clk_p` | input | 1 | 差分系统时钟正端 | 76 |
| `c0_sys_clk_n` | input | 1 | 差分系统时钟负端 | 77 |
| `c0_init_calib_complete` | output | 1 | 高表示初始校准完成 | 94 |
| `c0_ddr4_ui_clk` | output | 1 | 用户侧时钟，由 IP 输出 | 95 |
| `c0_ddr4_ui_clk_sync_rst` | output | 1 | UI 域高有效同步复位 | 96 |
| `dbg_clk` | output | 1 | 调试采样时钟 | 97 |
| `c0_ddr4_aresetn` | input | 1 | AXI 侧低有效复位输入 | 100 |
| `dbg_bus` | output | 512 | 内部调试观测总线 | 144 |

</div>

#### AXI AW

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `c0_ddr4_s_axi_awid` | input | 4 | 事务标识；请求与回应按 ID 匹配 | 101 |
| `c0_ddr4_s_axi_awaddr` | input | 29 | AXI 字节地址 | 102 |
| `c0_ddr4_s_axi_awlen` | input | 8 | 突发拍数减一 | 103 |
| `c0_ddr4_s_axi_awsize` | input | 3 | 单拍字节数的 log2 | 104 |
| `c0_ddr4_s_axi_awburst` | input | 2 | 地址递进方式 | 105 |
| `c0_ddr4_s_axi_awlock` | input | 1 | 锁定/独占属性，按 IP 支持的能力使用 | 106 |
| `c0_ddr4_s_axi_awcache` | input | 4 | 事务缓存属性 | 107 |
| `c0_ddr4_s_axi_awprot` | input | 3 | 保护属性 | 108 |
| `c0_ddr4_s_axi_awqos` | input | 4 | 服务质量属性 | 109 |
| `c0_ddr4_s_axi_awvalid` | input | 1 | 本通道有效，高有效；停顿时保持载荷 | 110 |
| `c0_ddr4_s_axi_awready` | output | 1 | 本通道接收就绪，高有效 | 111 |

</div>

#### AXI W

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `c0_ddr4_s_axi_wdata` | input | 64 | 当前通道的数据载荷 | 113 |
| `c0_ddr4_s_axi_wstrb` | input | 8 | 每字节一位，高允许写该字节 | 114 |
| `c0_ddr4_s_axi_wlast` | input | 1 | 本突发最后数据拍，高有效 | 115 |
| `c0_ddr4_s_axi_wvalid` | input | 1 | 本通道有效，高有效；停顿时保持载荷 | 116 |
| `c0_ddr4_s_axi_wready` | output | 1 | 本通道接收就绪，高有效 | 117 |

</div>

#### AXI B

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `c0_ddr4_s_axi_bready` | input | 1 | 本通道接收就绪，高有效 | 119 |
| `c0_ddr4_s_axi_bid` | output | 4 | 事务标识；请求与回应按 ID 匹配 | 120 |
| `c0_ddr4_s_axi_bresp` | output | 2 | 写响应/读响应状态 | 121 |
| `c0_ddr4_s_axi_bvalid` | output | 1 | 本通道有效，高有效；停顿时保持载荷 | 122 |

</div>

#### AXI AR

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `c0_ddr4_s_axi_arid` | input | 4 | 事务标识；请求与回应按 ID 匹配 | 124 |
| `c0_ddr4_s_axi_araddr` | input | 29 | AXI 字节地址 | 125 |
| `c0_ddr4_s_axi_arlen` | input | 8 | 突发拍数减一 | 126 |
| `c0_ddr4_s_axi_arsize` | input | 3 | 单拍字节数的 log2 | 127 |
| `c0_ddr4_s_axi_arburst` | input | 2 | 地址递进方式 | 128 |
| `c0_ddr4_s_axi_arlock` | input | 1 | 锁定/独占属性，按 IP 支持的能力使用 | 129 |
| `c0_ddr4_s_axi_arcache` | input | 4 | 事务缓存属性 | 130 |
| `c0_ddr4_s_axi_arprot` | input | 3 | 保护属性 | 131 |
| `c0_ddr4_s_axi_arqos` | input | 4 | 服务质量属性 | 132 |
| `c0_ddr4_s_axi_arvalid` | input | 1 | 本通道有效，高有效；停顿时保持载荷 | 133 |
| `c0_ddr4_s_axi_arready` | output | 1 | 本通道接收就绪，高有效 | 134 |

</div>

#### AXI R

<div align="center">

| Vivado formal | 相对 IP 方向 | 位数 | 语义 | wrapper 行号 |
|:---:|:---:|:---:|:---:|:---:|
| `c0_ddr4_s_axi_rready` | input | 1 | 本通道接收就绪，高有效 | 136 |
| `c0_ddr4_s_axi_rid` | output | 4 | 事务标识；请求与回应按 ID 匹配 | 137 |
| `c0_ddr4_s_axi_rdata` | output | 64 | 当前通道的数据载荷 | 138 |
| `c0_ddr4_s_axi_rresp` | output | 2 | 写响应/读响应状态 | 139 |
| `c0_ddr4_s_axi_rlast` | output | 1 | 本突发最后数据拍，高有效 | 140 |
| `c0_ddr4_s_axi_rvalid` | output | 1 | 本通道有效，高有效；停顿时保持载荷 | 141 |

</div>

## 功能实现

默认 x8 配置的物理写掩码为一位，原生 UI 写 mask 为八位。原生 app_en/rdy 和 wdf_wren/rdy 分别接受命令与数据，须满足控制器规定的相对时序；读返回按 rd_data_valid 采样。AXI 配置则是 AW/W/B/AR/R 五个通道，不要将两个顶层的信号拼成一个模块。原生 app_addr 按控制器规定的存储器地址粒度换算，AXI 侧使用字节地址。

## 输入组合与预期效果

- 校准未完成时检查客户端按启动契约保持；用带不同高地址位和 bank 的图样读回，分辨地址切片错误与数据 lane 错误。
- AXI 写时仅置 WSTRB 的一位：该字节更新；若转接原生 UI，需要正确转换 mask 极性。通道停顿期间保持有效与载荷，只推进已接受的阶段。
- 重新生成 IP 后重新提取端口；改为多 rank、不同颗粒、ECC/RDIMM、AXI/原生 UI 或不同复位/时钟选项时，以本工程生成物和 XDC 为准。端口清单不能证明布线正确、校准通过或时序收敛。

复查命令：`python -m verilog_generator bus-ports --top <IP模块名> --veo <实例模板.veo> <顶层.v或.sv>`。
