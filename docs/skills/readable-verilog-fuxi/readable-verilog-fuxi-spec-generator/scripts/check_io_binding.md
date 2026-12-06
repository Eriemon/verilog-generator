# check_io_binding.py

read_pin 定位 AOC 的目标料号与 ioConstraint 中唯一一个精确同名的 IO，读取封装管脚号、方向及电气标准。命令将四项与原理图要求分别比较；未知格式、重复绑定和错误料号均失败。仅检查指定端口的保存配置，不推断 bank 电压或板级连通。
