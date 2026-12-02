# 视频像素、显示链路和广播视频
先选处理边界：像素处理模块约定颜色、每拍像素数、同步和延迟；发送器/接收器另外约定 PHY、训练、参考时钟及板级时序。[AMD 原生视频端口](https://docs.amd.com/r/en-US/pg044_v_axis_vid_out/Video-Output-Interface) · [AMD DP 子系统实现](https://docs.amd.com/r/en-US/pg199-displayport-tx-subsystem/Introduction)

## Video | Native-Video | Parallel-Video | 视频图像处理 | 原生视频
项目统一的视频处理端口：输入时钟、行/场同步、VDE、像素数据，输出配对的行/场同步、VDE、像素数据；先确认极性、打包与流水延迟。

详细设计：[Video](video/video.md)

## HDMI
确认 Source/Sink、TMDS/FRL、EDID/DDC/HPD 以及 HDMI IP 向 RTL 暴露的像素或 AXI4-Stream 端口。

详细设计：[HDMI](video/hdmi.md)

## DisplayPort | DP
确认 Main Link、AUX、HPD、lane/rate 组合与训练成功条件；分别验证像素和链路状态。

详细设计：[DisplayPort](video/displayport.md)

## eDP | Embedded DisplayPort
面板链路还需确认供电、AUX 可用、主链路与背光启停顺序；具体延时由面板给出。

详细设计：[eDP](video/edp.md)

## V-by-One-HS | VByOne | V-by-One | VBO
确认发送端/接收端、lane 数、像素映射、HTPDN、LOCKN 和训练/有效数据切换。

详细设计：[V-by-One HS](video/v-by-one-hs.md)

## VGA
按目标显示模式确认有效区、前后肩、同步宽度与极性，核对数字 RGB 与板上 DAC。

详细设计：[VGA](video/vga.md)

## SDI
先确认具体 SDI 速率、映射、串行器或 SMPTE IP 边界，再约定采样字、通道数、TRS 和辅助数据位置。各速率不能直接互换。

详细设计：[SDI](video/sdi.md)

## SD-SDI; HD-SDI; 3G-SDI; 6G-SDI; 12G-SDI
根据制式选择映射、采样字节拍、并行流数及帧锁定判据。选定的名称应随规格保留。

详细设计：[SD-SDI](video/sd-sdi.md) · [HD-SDI](video/hd-sdi.md) · [3G-SDI](video/3g-sdi.md) · [6G-SDI](video/6g-sdi.md) · [12G-SDI](video/12g-sdi.md)

## MIPI
先选择摄像头/显示/控制协议，再选实际 PHY。

详细设计：[MIPI](video/mipi.md)

## D-PHY | MIPI D-PHY
确认 HS、LP 与时钟模式及专用 PHY 分工。

详细设计：[D-PHY](video/d-phy.md)

## C-PHY | MIPI C-PHY
按三线 trio 映射与符号编码处理，时钟从信号恢复。

详细设计：[C-PHY](video/c-phy.md)

## CSI-2 | MIPI CSI-2 | CSI2
按虚拟通道、数据类型与字节计数解析摄像头包。

详细设计：[CSI-2](video/csi-2.md)

## DSI | MIPI DSI
区分显示视频流与命令传输，并按面板手册完成初始化。

详细设计：[DSI](video/dsi.md)

## Camera-Link | Camera Link
经典 Camera Link，区分 Base/Medium/Full 的采集卡方向、像素 tap 和控制/串口。

详细设计：[Camera-Link](video/camera-link.md)

## DVP | Camera DVP
并行 CMOS 相机的 PCLK、帧/行有效与数据。

详细设计：[DVP](video/dvp.md)

## BT656 | BT.656 | ITU-R BT.656
标清 4:2:2 复用字流及嵌入式 SAV/EAV。

详细设计：[BT656](video/bt656.md)

## BT1120 | BT.1120 | ITU-R BT.1120
高清演播室数字接口，示例取并行 Y/C 两路。

详细设计：[BT1120](video/bt1120.md)
