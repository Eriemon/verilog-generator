# Microchip Libero SoC · 采集窗口的离线复核

此练习使用教学数据演示判定过程，不依赖其他技能、厂商许可证或连接的板卡。真实工程请保留原生文件和采集条件，对照主入口的厂商步骤取数。

## 输入与运行位置

复制整个技能，在其根目录运行。需要 Python 标准库。将一个原生窗口按采样顺序导出或转录为 CSV。`sample` 是窗口内连续样本号，所选信号按整数、0x 或 0b 表示。记录原工具标出的触发索引；即时触发或人工选中的变化点要另外标注。

- [capture.csv](capture.csv)

## 正常与失败用例

```shell
python scripts/check_capture_window.py examples/capture.csv --signal event --index 2 --value 1 --before 2 --after 2 --edge
python scripts/check_capture_window.py examples/capture.csv --signal event --index 3 --value 1 --before 1 --after 1 --edge
```

第一条应报告触发样本 2、5 个样本和空 issues。第二条的电平仍为 1，但前一样本也是 1，应非零退出并指出缺少上升沿。

## 按采样时钟读取 VCD

在 Identify Debugger 导出当前采集的 VCD，核对 instrumentation 对应的映像。当 VCD 中含有实际采样时钟时，按完整层次选择该时钟及信号，抽取每个上升沿的稳定值。若导出文件只含离散采样点而无时钟翻转，按原生窗口样本号导出或转录。 [vcd_to_samples.py](../scripts/vcd_to_samples.py)

```shell
python scripts/vcd_to_samples.py examples/edge_capture.vcd --clock trace.clk --probe event=trace.event --probe data=trace.payload --output samples.csv
python scripts/check_capture_window.py samples.csv --signal event --index 2 --value 1 --before 2 --after 2 --edge
```

随附 VCD 产生 5 个上升沿样本；第三个样本的 event 从 0 变为 1。重新运行时指定新的输出名。

## 回到工程中复验

交付原生会话与实际波形；数字逻辑观测不能替代 SerDes 眼图或引脚外部测量。 若窗口截断、样本跳号或比较值含 X/Z，结论为缺少确定证据。原生工具没有逐拍 CSV 时，保存原波形，另抄录所需窗口；本脚本不连接 JTAG。

[检查器](../scripts/check_capture_window.py)。
