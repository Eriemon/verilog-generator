# decode_hmic_training.py

按 Logos2 HMIC_S 表 2-22、2-23 从两条用户提供的原始端口值提取 coarse_slip_step、read_clk_ctrl、gate_win_size、gate_check_pass_raw、dbg_main 和 calib_error。检测到错误位即非零退出；错误位为零并不表示所有训练阶段已完成。数据须来自相同实例、同一次采样。
