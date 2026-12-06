# 紫光同创 PDS · 从多次状态观察判断链路

此练习使用教学数据演示判定过程，不依赖其他技能、厂商许可证或连接的板卡。真实工程请保留原生文件和采集条件，对照主入口的厂商步骤取数。

## 输入与运行位置

复制整个技能，在其根目录运行。需要 Python 标准库。保存厂商原始状态值并据当前 IP 的编码表译码。CSV 的 rate_gt_s 和 lanes 是协商结果，非 capability、吞吐率或配置上限；选取一个要求处于活动传输状态的连续观察窗口。

- [link.csv](link.csv)

## 正常与失败用例

```shell
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 2 --samples 3
python scripts/check_link_trace.py examples/link.csv --rate 5 --lanes 4 --samples 3
```

前者可确认教学窗口连续三次达到 Gen2 x2，后者因只协商到两条 lane 而非零退出。把最后一行改为 Recovery，则不再满足要求。

## 回到工程中复验

器件/板卡支持页只说明硬件能力；端口对照来自公开 Pango 生成工程 pango_pcie_top.v。最终寄存器及状态释义取当前 IP 随附手册。 一次 L0 快照、设备枚举、持续达到目标和应用层搬数是四项不同证据。存在合法省电转换时，应按测试目标另选活动窗口，不能把 L1 当作永久掉链。

[检查器](../scripts/check_link_trace.py)。
