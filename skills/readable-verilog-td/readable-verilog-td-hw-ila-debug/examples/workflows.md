# 安路 TD · 采集窗口的离线复核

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

## 回到工程中复验

CWC 中的历史 sample_num 不代表本次抓取成功。更新探针或深度则回到插核与实现；已有匹配映像时可以只做采集。 若窗口截断、样本跳号或比较值含 X/Z，结论为缺少确定证据。原生工具没有逐拍 CSV 时，保存原波形，另抄录所需窗口；本脚本不连接 JTAG。

[检查器](../scripts/check_capture_window.py)。
