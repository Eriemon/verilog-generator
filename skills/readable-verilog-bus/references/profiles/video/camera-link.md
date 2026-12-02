# Camera-Link 接口设计

## 模块边界

示例 camera_link_grabber 接相机，采用经典 Base 配置。Camera Link HS 是不同标准。先确认连接器、PoCL、tap geometry、Channel Link 解串器在 FPGA 内还是板外。

## 位宽与参数

Base 的一个 Channel Link 单元用 4 对数据加 1 对转发时钟，以 7:1 串化映射到 28 个并行位：24 个数据位及 FVAL/LVAL/DVAL、备用位。Medium/Full 有更多单元，常见有效数据为 48/64 位；按标准配置表、相机像素深度及 tap 映射逐位核对。

## 端口与采样

<div align="center">

| 示例信号 | 方向与位宽 | 功能及采样条件 |
|:---:|:---:|:---:|
| i_camera_link_clk_p / i_camera_link_clk_n / i_camera_link_data_p / i_camera_link_data_n | 输入，Base 1/1/4/4 位 | 集成解串时的相机到采集卡 LVDS 对；外置解串器则接其实际并行输出。 |
| i_camera_link_fval / i_camera_link_lval / i_camera_link_dval / i_camera_link_pixel | 本地解串后输入，1/1/1/24 位 | 本例高有效，并按相机是否使用 DVAL 判定像素。 |
| o_camera_link_cc / o_camera_link_sertc / i_camera_link_sertfg | 逻辑出/出/入，4/1/1 位 | CC1..4 从采集卡至相机；串行路径分别去相机和回采集卡，经适当收发器。 |

</div>

## 功能实现

拆分 LVDS/字对齐、端口 A/B/C 映射、tap 重排和本地视频输出。FVAL/LVAL 描述帧/行有效窗口，不能未经转换当作指定极性的 VSYNC/HSYNC 脉冲。

## 输入组合与预期效果

- 两个 tap 各送不同像素斜坡，核对输出列坐标交织方向。LVAL 低时给变化数据，本例不得增加有效像素数。

参考：[A3 Camera Link 标准入口](https://www.automate.org/vision/vision-standards/vision-standards-camera-link) · [NI Base/Medium/Full 配置说明](https://knowledge.ni.com/KnowledgeArticleDetails?id=kA00Z000000P7rmSAC)。
