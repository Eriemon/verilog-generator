# SSD 接口设计

## 模块边界

示例 ssd_block_frontend 提交逻辑块请求。M.2 形态不能决定协议；FTL、坏块和裸 NAND 操作通常由盘内控制器处理。

## 位宽与参数

示例本地 LBA=64 位、块长=4096 字节、并口=128 位，每块 256 拍；实际块格式从设备识别信息取得。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_ssd_lba / i_ssd_count | 输入，示例 64 / 16 位 | 本地 count 表示实际块数。 |
| o_ssd_done / o_ssd_error | 输出，各 1 位 | 按请求身份报告完成及错误。 |

</div>

## 功能实现

按 [NVMe](nvme.md) 或 [SATA](sata.md) 编码命令，明确写缓存、flush 和掉电后持久性。

## 输入组合与预期效果

- 相邻两块在 4 KiB 模式应读出 8192 字节；若盘格式改为 512 字节必须更新换算。

参考：[NVM Express 官方规范](https://nvmexpress.org/specifications/)。
