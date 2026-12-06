---
name: readable-verilog-compact
description: Use whenever writing or revising Verilog RTL or testbenches, including if/else chains, case items, task calls, loop bodies and nested control flow.
metadata:
  version: "v1.0.1"
---

# Verilog 过程语句紧凑写法

开始撰写或修改 Verilog 时与主责技能同轮读取。逐个检查过程体，将每个分支、case 项或循环体的直接子语句按语法计数。只有一条赋值、task 调用或系统任务调用的普通无名块可以省去包装，条件与受控语句写在同一行。任一分支有两条以上语句，该分支保留 `begin/end`，其他分支可以独立收紧。保留 `always` 的外层块、具名块、局部声明、属性、宏边界和依附于块的注释。

**普通条件链。** 同样适用于组合逻辑、时序逻辑、task/function 内的过程和测试台。`else begin if (…) … end` 只有在该块仅含这个 `if`、去块后所有 `else` 仍与原来的 `if` 配对时，才展开为 `else if`。保留判定顺序、四态下的未命中路径、调用次数及副作用。两个独立的 `if` 仍可同拍执行。

```verilog
// 测试台：前两臂各调用一次 task，最后一臂还要登记应答数。
if(i_abort)cancel_transfer;
else if(i_retry)retry_transfer;
else begin
	record_response(i_data);
	response_count = response_count + 1;
end
```

**case 与循环。** 简单 case 项可以写为 `ST_READ:read_word;`。逐项保留标签顺序、匹配类型和 default 行为。过程循环如 `for(i = 0; i < 8; i = i + 1)check_lane(i);`、`repeat(2)sample_bus;` 和 `while(has_data)read_word;` 也按循环体的语句数处理。保留循环边界、迭代条件、时序控制和采样次数。generate 循环的命名层次仍按原结构处理。

**时序赋值与嵌套使能。** 单赋值分支可收紧。外层命中且内层条件为假时，核对原来的保持行为。去掉块会改变 `else` 归属时保留该块。只有两层均无 `else`、判断无副作用且四态行为一致时，才可合并嵌套条件。

**状态机。** 保留次态默认值、状态说明和显式保持。有条件选择的状态项保留块，只有一条赋值的项可紧跟冒号书写。

交付前重新解析并核对每个 `else` 的归属。对改变条件结构的候选，比较更新与保持路径，覆盖外层真而内层假、竞争输入和未知值。仅需缩短版式时保留逻辑分支；合并不同分支体属于[分支化简](../readable-verilog-branch-simplify/SKILL.md)。
