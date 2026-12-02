# V-by-One-HS 接口设计

## 模块边界

示例 `vbyone_panel_tx` 向平板接收端传送视频。区分外置 serializer 的像素并口和 FPGA 集成 TX/GT 的编码接口，指定 HS 版本、lane 与 region 映射。

## 位宽与参数

输入像素宽取颜色分量、色深及每拍像素数；例 RGB 10 bpc×1=30 位。串行差分对数取面板配置；每 lane 的封装字节数与有效像素位数不能互换。

## 端口与采样

<div align="center">

| 示例端口（相对 FPGA 模块） | 方向与位宽 | 功能、极性与采样 |
|:---:|:---:|:---:|
| i_vbyone_pixel_clk / i_vbyone_de / i_vbyone_pixel | 输入 1/1/3×BPC×PPC 位 | 本例上升沿、DE 高表示活动像素。 |
| i_vbyone_htpd_n / i_vbyone_lock_n | 输入，各 1 位 | 接收端低有效指示；按 TX 器件规定同步处理连接与 CDR 锁定。 |
| o_vbyone_video_enable | 输出，1 位 | 本例发送策略状态，高表示允许正常视频。 |

</div>

## 功能实现

根据 HTPDN 进入启动序列；按配对芯片状态机发送 CDR 训练及对齐序列，完成规定步骤后才发正常视频。LOCKN 拉低本身不证明所有 lane 的像素已对齐。

## 输入组合与预期效果

- 接收端未准备好时不发有效画面；连接后经历训练并进入视频。
- 分别在每个 region 的首末像素打不同标记，检查边界无互换；工作中失锁应回到协商的训练/消隐状态。

参考：[THine V-by-One HS 标准节选](https://www.thine.co.jp/files/user/img/corporate/VBOSTD-V1P52-0000_Abridged%2BEdition.pdf) · [LOCKN 的含义](https://www.thine.co.jp/en/support/faq/detail/id%3D795)。
