---
name: readable-verilog-gowin-spec-generator
description: Convert board and interface requirements into a Gowin EDA specification with device selection, CST pin assignments and SDC clock requirements.
metadata:
  version: "v1.0.0"
---

# 高云 Gowin EDA · 设计规格编制与核对

把板卡和功能需求整理为面向当前 Gowin 器件的可验证规格。

## 输入与适用范围

核对 .gprj 所选器件与封装，取得板卡原理图、接口资料及预期处理能力。

## 工程操作

1. 按功能和时钟域定义方向、宽度、复位、吞吐、反压或有效条件。对于双向接口分别描述读、写和换向。
2. 用 CST 对照封装管脚、bank 和复用功能，用 SDC 对照参考时钟、外部延迟和例外的设计理由；不能从端口名推断电压或极性。
3. 为正常、边界与异常行为指定可观测的结果，已有 RTL 时比较正式接口。涉及 IP 的约束应区分功能需求和当前器件允许的参数。

## 把逻辑、管脚和接口预算落实为可评审输入

| 检查点 | 在当前工程中具体怎么做 | 不符合时的处理 |
|---|---|---|
| 器件选择 | 从 GPRJ 和板卡确定订货号、封装、速度与 bank 条件；配置复用脚要记录项目中对应开关。 | 其他板卡的 CST 只能作为线索，不可直接成为本板 pinout。 |
| 接口契约 | 按通道列出 master/slave、位宽、有效/就绪、复位与时钟。对于双向端口分别写驱动、采样与释放的时刻。 | SDC 输入和输出预算分别来自对端与板级延迟，不能从 inout 声明自动推导。 |
| 验收点 | 为每类事务约定可比样本、停顿、首个有效拍和不允许的状态，注明通过仿真、实现或板上观察验收。 | 某一阶段无相应输入时单列缺项，不将其他阶段的成功移作证明。 |

### 需求如何变成可执行检查

用 GPRJ 的目标器件与顶层确认工程身份。对一个有时钟的接口分别填写 CST 引脚/电气选择、SDC 时钟与 RTL 有效沿；对照一笔有效事务找出规格中仍无来源的输入条件。

## 执行入口

- [check_design_spec.py](scripts/check_design_spec.py)：单时钟规格字段检查；可选用 pyslang 核对给定顶层的正式端口。多时钟和板级约束须另外评审。

命令形式（以实际工程输入替换占位符）：

```text
python scripts/check_design_spec.py <规格.json> [RTL 源文件 ...]
```

## 验收与停止条件

提交接口/约束映射、验收用例及无法由工程证明的条件。

## 本技能示例

用 `$readable-verilog-gowin-spec-generator 根据当前 .gprj 工程、板卡引脚表与接口需求写规格，标出尚缺的复位极性、时钟频率和可验证的首笔事务。` 调用。具体输入、正反例和复现命令见[规格草案、目标对照与缺项反例](examples/workflows.md)。

## 官方文档依据

- [SUG935 设计物理约束](https://cdn.gowinsemi.com.cn/SUG935.pdf)
- [SUG940 设计时序约束](https://cdn.gowinsemi.com.cn/SUG940.pdf)
