# E2 动态预算反事实对照：calibration-30

> 日期：2026-08-08  
> 硬件：单卡 NVIDIA GeForce RTX 4090（24GB）  
> 数据：R2R-CE `val_seen`，固定 episode ID `1..30`  
> 定位：开发集校准；单次采样种子，不构成正式论文主结果。

## 对照协议

所有有效变体与 F32 使用同一模型、数据、episode、单环境和记录方式，目标为匹配 F32 的
实际平均总视觉 token `166.8`（允许 ±3%）。

- **Fixed F32**：`length_threshold=32`。
- **Normalized-Time**：前 60 个环境步 F16，之后 F64；只读取 `env_step`。
- **Random-Dynamic**：每个 episode 从 `{35,55,75}` 伪随机选取一次切换点，之前 F16、之后 F64；
  不读取指令、位置、场景或模型输出。

## 有效结果

| 变体 | SR | SPL | NE | Avg Total Tokens | 相对 F32 token 差异 | Avg Steps | p50 / p95 调用延迟 (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed F32 | 0.533 | 0.494 | 5.882 | 166.8 | 0.0% | 77.9 | 209.2 / 224.2 |
| Normalized-Time | 0.467 | 0.426 | 5.440 | 170.6 | +2.3% | 77.9 | 200.9 / 252.3 |
| Random-Dynamic | 0.567 | 0.506 | 5.380 | 165.0 | -1.1% | 72.8 | 199.0 / 249.7 |

## 当前解释边界

1. 两条动态对照都达成成本匹配；Time 没有优于 Fixed F32。
2. Random-Dynamic 在这个小型、单 seed `val_seen` 校准集上略高于 Fixed F32。这可能是采样方差或
   动态预算位置的偶然收益，**不能**写成“随机优于固定”或“动态预算有效”的论文主张。
3. 后续 Oracle Headroom 必须在同成本下同时优于 Fixed F32、Normalized-Time 和 Random-Dynamic，
   才能把收益归因于阶段语义而不是动态切换本身。
4. R021 首次实现错误被保留：预算判断错误固定为 step 60，导致逐步预算序列与 Time 完全一致；
   该次 R021a/R021 仅作为失败记录，不参与上表。

## 原始产物

- [R020 Time smoke](../R020a-time-smoke5/)
- [R020 Time calibration](../R020-time-calibration30/)
- [R021c Random smoke](../R021c-random-smoke5/)
- [R021d Random calibration](../R021c-random-calibration30/)
- [R021a 失效实现归档](../R021a-random-smoke5-failed-captured60/)
- [R021 初次失效 calibration 归档](../R021-random-calibration30-failed-captured60/)
