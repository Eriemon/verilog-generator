# CXL 接口设计

## 模块边界

示例 cxl_memory_device 面向 Type 3 内存扩展设备的控制器用户侧；链路和一致性协议由选定硬核/控制器承担。

## 位宽与参数

PCIe 物理 lane 与内部数据口独立。例：缓存线 64 字节、用户总线 256 位时交付一条线需两拍；地址、tag、poison 宽度/粒度查实现。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_cxl_req_valid / o_cxl_req_ready / i_cxl_addr | 入/出/入，1/1/地址宽 | 本地接收解析后的内存请求。 |
| o_cxl_rsp_valid / i_cxl_rsp_ready / o_cxl_rsp_data | 出/入/出，1/1/256 位 | 按事务标记返回本地数据。 |

</div>

## 功能实现

CXL.io 配置路径和 CXL.mem 访问路径分别验证，记录 HDM decoder 的地址映射、设备内存范围与错误传播。Type 3 不应被描述为必备 CXL.cache 请求端。

## 输入组合与预期效果

- 设备在 CXL.io 已枚举但内存窗口未配置，不能当作主机已可访问容量；配置后对两个不同映射地址写读比对。

参考：[CXL Consortium CXL 3.2 规范](https://computeexpresslink.org/wp-content/uploads/2024/11/CXL-Specification_rev3p2_ver1p0_2024October2_evalcopy.pdf)。
