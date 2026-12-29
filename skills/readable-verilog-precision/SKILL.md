---
name: readable-verilog-precision
description: Evaluate fixed-point widths or replay complete RTL model candidates after explicit opt-in from readable-verilog-generator. Never change the approved spec or golden.
metadata:
  version: "v1.0.0"
---

# 精度与位宽搜索

1. **确认入口**　仅处理[总调度](../readable-verilog-generator/SKILL.md)在用户同意后返回的 `prepare_precision`。未答复等候，拒绝则跳过。
2. **选方法**　独立定点信号用 `signals`。多级、反馈、自定义舍入用 `candidates` 回放。核实范围、符号、误差限和采样条件，缺失先问。控制与握手必须精确。
3. **准备输入**　按[输入格式与模型模板](references/usage.md)写入 `next_action.path`，复制该动作的 `golden_sha256`。不改原模型和 golden。
4. **执行**　原样运行 `next_action.resume_after_work`。命令形式如下，令牌只用本次返回值。

   ```powershell
   & $py -B -m verilog_generator dispatch --work-dir $work --precision-search run $token --brief
   ```

5. **交付**　读取 `next_action.report`，列出候选位宽、误差、失败拍和存储估计。区分单信号范围结论与整机样本结果。保留原规格执行 `argv_keep`，采用候选执行 `argv_revise`，重新确认规格和建模。
