# E1 固定预算扫描：calibration-30

> 日期：2026-08-08  
> 硬件：单卡 NVIDIA GeForce RTX 4090（24GB）  
> Split：R2R-CE `val_seen`，固定 episode ID `1..30`  
> 状态：三轮均 exit `0`；**开发集校准证据，不是正式论文主结果。**

## 实验问题

缩短 Uni-NaVid Online Visual Token Merging 的短期历史帧窗口，会把模型推向什么样的性能—成本取舍？

唯一运行时变更为 `online_process_tensor(..., length_threshold=B)`：

- F64：`B=64`，原始窗口参考；
- F32：`B=32`；
- F16：`B=16`。

当前帧 64 token、模型权重、视觉编码器、长期合并逻辑和相似度阈值均保持不变。
所有 token 指标均来自实际 `token_steps.jsonl`，而非用 `B` 代替 token 数。

## 初步结果

| 变体 | SR | SPL | NE | Avg Total Tokens | P95 / Peak Tokens | 单次推理 p50 / p95 (ms) | 峰值显存 | 30 episode 墙钟 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| F64 | 0.600 | 0.539 | 4.118 | 208.0 | 323 / 328 | 213.1 / 244.9 | 18137 MiB | 8:09.71 |
| F32 | 0.533 | 0.494 | 5.882 | 166.8 | 194 / 195 | 209.2 / 224.2 | 18013 MiB | 8:24.63 |
| F16 | 0.367 | 0.201 | 8.129 | 128.3 | 136 / 145 | 196.2 / 212.6 | 17915 MiB | 17:51.76 |

相对 F64：F32 的平均总视觉 token 减少约 19.8%，SR 下降 6.7pp；F16 减少约 38.3%，SR 下降 23.3pp、SPL 下降 33.8pp。

## 结论与边界

1. **E1 通过。** F16 是清晰的 Fixed-Tight 候选：成本显著低于 F64，同时导航性能出现可测且较大的损失。因此可以进入 E2/E3，检验动态阶段预算能否在相近平均 token 下恢复部分性能。
2. **不能声称端到端加速。** 虽然 F16 的单次模型调用 p50 更低，但平均执行步数为 233.5（F64 为 69.6），导致完整 30-episode 墙钟显著更长。这是导航决策变差导致的更长轨迹，而不是运行异常。
3. **F32 可作为温和压缩点，F16 可作为紧预算点。** 后续 Oracle/Time/Random 需要以真实 `Avg Total Tokens` 匹配，而不是直接匹配帧阈值。
4. 不将这 30 个 `val_seen` episode 写成泛化结论：尚未做多 seed、paired bootstrap、配置冻结后的 `val_unseen` 评测；推理包含采样，故只作为开发阶段趋势。

## 原始产物

- [F64 原始日志与 stats](../R010-f64-calibration30/)
- [F32 原始日志与 stats](../R011-f32-calibration30/)
- [F16 原始日志与 stats](../R012-f16-calibration30/)

每个目录包括：`environment.txt`、`run.log`、`gpu.csv`、`token_steps.jsonl`、`result/log/stats_*.json` 和退出码。
