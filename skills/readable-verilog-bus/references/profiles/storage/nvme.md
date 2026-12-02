# NVMe 接口设计

## 模块边界

示例 nvme_queue_engine 对接 PCIe 主机内存与控制器寄存器；普通 endpoint 不会自动成为 NVMe 主机。

## 位宽与参数

典型 NVM 命令 SQE=64 字节，CQE=16 字节；SLBA=64 位，NLB 为零基编码。队列深度和 PRP/SGL 方式按能力协商。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_nvme_slba / i_nvme_req_valid / o_nvme_req_ready | 入/入/出，64/1/1 位 | 本地接口上升沿接受一笔请求。 |
| o_nvme_cid / o_nvme_cpl_valid | 输出，16/1 位 | 按 CQ 项 phase tag 与 CID 匹配完成。 |

</div>

## 功能实现

描述符和数据指针可见后更新 SQ tail doorbell。按 CQ head、phase 和状态消费，区分命令 ID 与逻辑块号。

## 输入组合与预期效果

- NLB=0 表示一块；不同 CID 反序完成时分别回收缓冲。队列环绕后旧 phase 的 CQE 不应再次交付。

参考：[NVM Express 官方规范](https://nvmexpress.org/specifications/)。
