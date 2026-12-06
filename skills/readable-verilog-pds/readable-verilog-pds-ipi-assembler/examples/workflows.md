# 紫光同创 PDS · 检查系统边界、单一驱动及地址窗口

此练习使用教学数据演示判定过程，不依赖其他技能、厂商许可证或连接的板卡。真实工程请保留原生文件和采集条件，对照主入口的厂商步骤取数。

## 输入与运行位置

复制整个技能，在其根目录运行。需要 Python 标准库。把本轮原生系统导出的端点方向、宽度、时钟与复位归属，以及连接和地址窗口转录到 JSON。经宽度转换、CDC 或 reset bridge 时，在模型中写出桥的两侧端口，不能用一个例外开关吞掉不匹配。

- [connected.json](connected.json)
- [overlap.json](overlap.json)

## 正常与失败用例

```shell
python scripts/check_system_connections.py examples/connected.json
python scripts/check_system_connections.py examples/overlap.json
```

第一条应有两条有效连接、两个地址窗口。第二条在同一 master 的地址空间形成重叠并非零退出。也可在工作副本改变 sink 的时钟域验证域错误。

## 回到工程中复验

保存原生 block 描述、生成 wrapper、展开日志和必要的硬件移交文件；画布中有连线只证明编辑状态。 原生设计还要针对总线协议、时钟频率、复位极性、中断、未使用端口和顶层展开逐项核对，此核查只覆盖转录的同步接口合同。

[检查器](../scripts/check_system_connections.py)。
