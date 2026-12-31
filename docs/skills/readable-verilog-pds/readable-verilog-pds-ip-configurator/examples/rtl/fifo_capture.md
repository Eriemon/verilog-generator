# FIFO 顶层与事务探针

封装将高有效同步复位和共同上升沿时钟接入 sample_fifo。write_fire 在非满且非复位时传递写请求；read_fire 在非空且非复位时传递读请求。两个独立的寄存器分别记录采样沿接受的操作，让调试探针与送入存储器的实际使能一致。满时屏蔽写使能可防止地址回绕覆盖第一笔未读数据。

两个独立时序过程分别维护一个探针输出。两个接近阈值指示在实例区显式接线，避免与控制实际接受条件的 full、empty 混淆。

端口分组分别说明操作前的队列状态和采样沿后的接受标志。读写门控的职责注释各自紧贴对应的连续赋值，以便从探针回查真正送入 IP 的使能。

本例将 `i_clk`、`i_rst`、`i_wr_en`、`o_full`、`o_write_accepted`、`i_rd_en`、`o_empty`、`o_read_accepted`、`write_fire`、`read_fire`、`unused_almost_full`、`unused_almost_empty` 显式声明为单比特向量 `[0:0]`，位选索引为 0。两个接受标志仍分别按写入和读取条件锁存。
