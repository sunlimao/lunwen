# R006：纯观测 Token 日志与成对无扰动验证

## 目标

在不修改模型输入、缓存、动作解析和 Habitat 交互的前提下，记录每次模型调用后的视觉 token 组成，并通过相同随机种子的 `control/tokenlog` 成对 smoke-5 验证插桩不改变指标。

## Token 口径

- `Current`：当前高分辨率观测，固定 64 tokens。
- `Short`：在线缓存最近最多 64 帧，每帧 4 tokens。
- `Long`：超过短期窗口的历史经余弦相似度合并，每个长期单元 1 token。
- `Total`：`Current + Short + Long`，即该次模型调用注入的视觉 tokens。
- `new_frames`：自上一次模型调用以来累计的新环境观测数。
- 待执行动作复用步骤不调用模型，因此不写成一条虚假的 token 推理记录。

## 状态

- 状态：`DONE`
- GPU：RTX 4090 24GB
- Split：R2R-CE `val_seen`
- Episodes：1、2、3、4、5
- 配对变体：`control`、`tokenlog`

## 成对无扰动验证

- `control` 退出码：`0`
- `tokenlog` 退出码：`0`
- 两个变体各完成 5 个 episode。
- 5 份指标 JSON **逐字段完全一致**，包括动作产生的路径长度、最终距离、SR、SPL、执行步数和 seed。
- SR=`0.6`，平均 SPL=`0.5868336269`。这里只用于一致性验证，不作为正式基线结论。
- control 总耗时：`2:16.15`
- tokenlog 总耗时：`2:14.67`
- 本次波动下未观察到可归因于日志的额外耗时。

结论：R006 插桩是只读的，没有改变本次配对实验的导航行为和指标。

## Token 结果

共记录 `176` 次真实模型调用：

| 指标 | 结果 |
|---|---:|
| Current tokens | 始终 64 |
| Short tokens | 4--256 |
| Long tokens | 0--1 |
| Total mean | 203.73 |
| Total p50 | 204 |
| Total p95 | 321 |
| Total peak | 321 |

去掉每个 episode 的第一次模型调用后，推理延迟共 171 个样本：mean=`206.08ms`、p50=`205.54ms`、p95=`234.71ms`。

## 资源

- 峰值显存：`18143 MiB`
- 峰值 GPU 利用率：`93%`
- 峰值功耗：`242.38 W`
- 无 OOM、Traceback 或 RuntimeError。

## 结论边界

4/5 个 episode 刚刚超过 64 帧，因此触发了长期合并，但 Long 最大只有 1 token。R006 足以证明字段定义、日志落盘和首次长期合并正确；不能用来分析长轨迹上的长期 token 增长，也不能用于判断 IP-Budget 的效果。该问题将在后续 calibration episode 中观察。

## 失败尝试保留

首次配对运行错误地假定 Habitat 按传入列表顺序迭代 episode，在完成 2 条后被顺序断言主动终止，未进入 tokenlog 变体。修正为 `env.reset()` 后读取真实 episode ID、再设置对应模型随机种子。失败日志保存在 `failed-attempts/order-assertion/`，未覆盖或冒充正式结果。
