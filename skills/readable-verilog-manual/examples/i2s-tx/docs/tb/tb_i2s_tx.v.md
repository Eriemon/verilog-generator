# 串行发送自检　tb_i2s_tx.v

## 职责与接口

tb_i2s_tx 同时连接两种配置。run_case 用 scenario 选择激励和被检查实例，用 cycles 指定检查的系统时钟拍数。场景 0 和 2 使用 16 位、四分频，场景 1 使用 8 位、二分频。

## 实现与时序

下降沿驱动复位、左右样本及提交位。下一上升沿后 1 ns 读取五个输出。任务从场景起点和经过拍数计算声道、槽内下标和应发的样本位，独立于发送器内部计数器。SAMPLE 的末列依次给出位时钟、声道、串行数据、帧首和欠载。

## 边界与失败

四态比较把未知值也视为错误。失配打印场景号、拍号、期望和实际值。超时为 10000 ns。失败通过 Icarus 扩展 $finish_and_return 返回非零状态。

## 复现与验证

按顺序核对 CHECK 的 272、212、14 拍以及最后的 PASS。逐拍参考记录见 reports/simulation.txt。

在示例工程根目录执行以下命令。

```text
iverilog -g2001 -Wall -s tb_i2s_tx -o sim.vvp rtl/i2s_tx.v tb/tb_i2s_tx.v
vvp sim.vvp
```

<!-- source-sha256: 000c8dc4957e4c082ed971a402141c321911be0a5d5e2b63ff12246c4ce6f559 -->
