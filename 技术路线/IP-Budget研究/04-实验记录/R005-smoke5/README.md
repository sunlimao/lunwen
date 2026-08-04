---
experiment_id: IPB-GPU-260803-005
run_id: R005
status: done
model: uninavid-7b-full-224-video-fps-1-grid-2
split: val_seen
episodes: [1, 2, 3, 4, 5]
gpu: NVIDIA L40 46GB
---

# R005 Uni-NaVid 五 Episode 稳定性测试

> 日期：2026-08-03  
> 状态：`DONE`

## 目的

连续运行固定 `val_seen` episode `1--5`，验证无 OOM、无显存持续上涨、结果逐回合落盘，并为 RTX 4090 迁移作出第一次可靠判断。

## 实验约束

- 官方 Original Online Visual Token Merging，不修改动作逻辑。
- 单环境串行评估。
- 数据集严格按 episode ID 排序为 `1, 2, 3, 4, 5`。
- 固定 NumPy seed `42`。
- 运行后额外 `agent.reset()` 仅刷新最后一回合 GIF；所有指标已经落盘，不影响动作和结果。

## 判定标准

- 退出码为 `0`，五个 `stats_*.json` 均存在。
- 五回合均无 OOM、EGL 或场景加载错误。
- 峰值显存不随回合单调增长。
- 若峰值保持不高于约 `18--19 GB`，则 24 GB RTX 4090 具备运行当前基线的充足余量，可进入同一 smoke-5 实机复测。

## 结果

- 退出码：`0`
- 完成产物：5 份 `stats_*.json`、5 个 GIF
- 峰值显存：`18198 MiB`
- 峰值 GPU 利用率：`93%`
- 峰值功耗：`182.13 W`
- 总耗时：`3:38.69`
- 最大 CPU RSS：`12151272 KB`（约 11.6 GiB）
- 成功：4/5，SR=`0.8`
- 平均 SPL：`0.7946907479`
- OOM / Traceback：无

## 结论边界

R005 证明 L40 上的五回合连续推理链路稳定，并给出了约 18.2GB 的显存参考。该运行只有 5 个 episode、2 个场景且仅运行一次，不构成正式基线复现。后续 R007 在相同 episode 上得到不同动作结果，说明仅固定 NumPy seed 仍不足以保证推理完全确定，因此本结果不能用于 GPU 间精度比较。
