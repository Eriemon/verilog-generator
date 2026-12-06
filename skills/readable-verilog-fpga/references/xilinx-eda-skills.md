# AMD / Xilinx 厂商技能

按本步操作选用本地 Ross 技能。Vivado 综合或布局布线等通用工程操作可交给已有的工程脚本，或宿主提供的 `vivado-developer`；该技能单独分发。

## Vivado 工程与 RTL

| 当前操作 | 技能名 |
|---|---|
| 生成系统规格 | `vivado-spec-generator` |
| 配置官方参考设计 | `vivado-ced-configurator` |
| 配置单个 IP | `vivado-ip-configurator` |
| 组装多 IP 的 Block Design | `vivado-ipi-assembler` |
| 运行或诊断 RTL 仿真 | `vivado-simulate-rtl` |
| 运行 RTL lint | `vivado-rtl-lint` |
| 定位综合展开错误 | `vivado-rtl-elaboration-analysis` |
| 处理 TIMING 方法学检查 | `vivado-timing-methodology-checks` |
| 把平坦工程转换为 DFX | `vivado-convert-flat-to-dfx` |
| 在综合网表插入 ILA | `vivado-netlist-debug-insert` |
| 工程版本管理与重建 | `vivado-revision-control` |

## 板上调试

| 当前操作 | 技能名 |
|---|---|
| 设置 ILA 触发并采集波形 | `hw-ila-debug` |
| 读写 VIO 探针 | `hw-vio-debug` |
| 检查 DDRMC 校准 | `hw-ddrmc-debug` |
| 检查 GT 链路及眼图 | `hw-ibert-gt-debug` |
| 诊断 NoC 事务错误 | `hw-noc-debug` |
| 测量 NoC 带宽和延迟 | `hw-noc-perfmon` |
| 诊断 PCIe 链路训练 | `hw-pcie-link-debug` |

## Vitis HLS

| 当前操作 | 技能名 |
|---|---|
| MATLAB 转 C++ | `hls-matlab-to-cpp` |
| 设计 HLS 架构 | `hls-architect` |
| 按目标优化 | `hls-optimize` |
| 运行 csim、综合、协同仿真或实现 | `hls-run-flow` |
| 查询顶层与源清单 | `hls-component-basic-info` |
| 读取综合报告 | `hls-synth-report` |
| 读取协同仿真报告 | `hls-cosim-report` |
| 读取实现后时序与资源报告 | `hls-impl-report` |
| 判断可综合性 | `hls-synthesizable` |
| 核对 pragma 作用域 | `hls-pragma-scope` |
| 计算 performance pragma 目标 | `hls-perf-pragma` |
| 诊断 II 违例 | `hls-ii-diagnose` |
| 循环流水化 | `hls-pipeline` |
| 循环展平 | `hls-flattenable` |
| 分解多流流水线 | `hls-pipe-decomp` |
| 设计 dataflow 区域 | `hls-dataflow` |
| 查询 dataflow 进程与通道 | `hls-dataflow-infos` |
| 分析 AXI burst 推断 | `hls-burst-inference` |
| 数组转流 | `hls-array-to-stream` |
| 识别 stencil 模式 | `hls-stencil-pattern` |
| 设计行缓冲 | `hls-line-buffer` |

## Vitis 系统与 AI Engine

| 当前操作 | 技能名 |
|---|---|
| 标注平台 PFM 属性 | `vitis-platform` |
| 创建嵌入式平台、应用及启动镜像 | `vitis-embedded` |
| 链接与打包系统 | `vitis-system` |
| 迁移 Classic 工作区 | `vitis-classic-migration` |
| 创建或构建 AIE 组件 | `vitis-aie` |
| 编写 AIE kernel 与 graph | `vitis-create-aie-kernel` |
| 配置 AIE INT8 MAC | `vitis-aie-int8-mac` |
| 运行已编译的 AIE 仿真 | `vitis-aie-simulation` |
| 子系统仿真 | `vitis-vss-simulation` |
| 功能仿真 | `vitis-functional-sim` |
| 运行硬件仿真 | `vitis-hardware-emulation` |
| 分析 AIE 性能 | `vitis-aie-profile` |
| 分析 PL 性能 | `vitis-pl-profile` |
| 分析主机侧性能 | `vitis-host-profile` |

## 嵌入式系统与分段配置

| 当前操作 | 技能名 |
|---|---|
| 初始化 Yocto 环境 | `esw-yocto-source-setup` |
| XSA 转 SDT | `esw-xsa-to-sdt` |
| SDT 转 machine 配置 | `esw-gen-machine-conf` |
| 构建 Yocto 镜像 | `esw-yocto-build` |
| QEMU 启动镜像 | `esw-runqemu` |
| JTAG 临时启动 | `esw-jtag-boot` |
| 写入启动闪存 | `esw-program-flash` |
| 解释分段配置 | `segcfg-overview` |
| 核对引脚和硬核约束 | `segcfg-design-considerations` |
| 运行分段配置设计检查 | `segcfg-design-check` |
| 集成 AIE | `segcfg-aie` |
| 核对分段配置与 DFX 的组合 | `segcfg-dfx` |
| 用 Hardware Manager 编程 | `segcfg-hw-manager` |
| 创建和验证 PL 重载变体 | `segcfg-pl-reload` |

## Vitis AI

| 当前操作 | 技能名 |
|---|---|
| 选择量化流程 | `vai-quantization-guide` |
| 移除模型量化 | `vai-dequantize-model` |
| 量化 FFN 层 | `vai-ffn-quantization` |
| 选择前端编译参数 | `vai-fe-args` |
| 调优编译配置 | `vai-flag-configuration` |
| 分析 NPU 分区 | `vai-partition-analysis` |
| 分析模型性能 | `vai-perf-analysis` |
| 分析 DDR 带宽 | `vai-peak-bandwidth-analysis` |
| 识别自定义算子候选 | `vai-custom-op-candidates` |
| 实现单个自定义算子 | `vai-custom-op-implementation` |
| 协调多个自定义算子 | `vai-custom-op` |
| 开发自定义 AIE 内核 | `vai-aie-kernel-development` |
| 分析 AIE 编译器优化 | `vai-aie-compiler-oriented-optimizations` |

仅当所需 Ross 技能本地缺失时，向用户提供 [AMD Ross 安装说明](https://github.com/Xilinx/ross-ai-assistant/blob/main/docs/getting-started/README.md)，并且询问用户是否需要安装。
