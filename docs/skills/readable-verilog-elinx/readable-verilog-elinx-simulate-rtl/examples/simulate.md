# simulate

在新工作目录通过 `vsim -c -do simulate.do` 运行。脚本创建并映射 work 库，先编译 DUT 和自检台，再加载 testbench 顶层。错误中断返回失败；由 transcript 终止标志确认是否跑完比较。脚本只演练纯 RTL。生成 IP 的仿真需要把该 IP 的模型及目标器件库映射加入工程脚本。
