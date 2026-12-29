# DUT 实际采样与调度回归

对应 `tests/workflows/test_dut_observation.py`。测试在独立临时工程中运行真实 WaveDrom、Python 模型、pyslang 和 Icarus。只替代人工确认弹窗。

`setUp` 建立可配置极性的反相器，场景依次驱动 0、1，独立规定期望为 1、0。`write` 复用已有双语头和格式化器，使注释或排版问题不会遮挡待测行为。`approve` 先请求展示，再将返回的规格摘要传回调度器。版本检查其余部分按真实流程执行。

| 测试 | 对照方法与判据 |
|---|---|
| `test_wrong_dut_cannot_be_hidden_by_stimulus_or_trace_fields` | 先确认正确设计通过，再把反相器改成直通，正常 TB 应报实际失配。反向激励、把 DUT 值用于周期列、未执行分支引用 DUT 三种情况均应退回 TB。逐次检查 TB 文件字节不变。 |
| `test_tb_parameter_must_match_case` | 默认配置下拒绝隐含的实例覆盖。同一实例参数在场景明确指定后通过。 |
| `test_bad_stimulus_is_returned_to_bench_even_if_output_differs` | 仅改变输入顺序，即使打印的输出也与模型不同，仍先指出实际输入端口。 |
| `test_unselected_generate_instance_is_not_probed` | 两个分支使用同名 DUT，核对只记录实际启用的层次路径。 |
| `test_requested_synthesis_is_not_signed_off_by_icarus` | 要求 Vivado 综合，核对功能仿真已完成，宿主没有收到完成建议。 |
| `test_cli_resumes_after_default_compile_failure_report` | 通过公开 CLI 引入缺失模块，再恢复原 TB。保留受阻报告并验证原目录可以直接续跑。 |
| `test_new_objective_must_not_trust_changed_cached_assets` | 改变缓存的首拍输入，再更换目标。调度器必须拒绝复用该讨论稿。 |
| `test_documented_script_requires_approval_and_runs_afterwards` | 直接调用文档中的 full.py，确认审批前停止、审批后可用有效 golden 通过。再换为标量期望和反向输入，核对真实激励检查仍生效。 |

approve 在模拟规格批准后检查总调度已进入精度提问，再以本次令牌模拟用户明确跳过搜索。对拍、错误注入与宿主目标仍由原有路径实际执行。
