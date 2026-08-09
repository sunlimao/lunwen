# R024: Oracle Kill Test 100

## 运行身份

- 日期：2026-08-08
- 设备：RTX 4090 24GB
- 运行：`R024-Oracle`
- 数据：R2R-CE `val_seen`，episode ID `1..100`
- 退出状态：`0`
- 墙钟时间：25分21秒

## 冻结配置

Distance-only Online-Replan Oracle。控制器只读取当前与历史的
`distance_to_goal`，不读取动作、目标方向、参考路径或指令答案。

- MOVE：16帧预算
- DECISION / GOAL：64帧预算
- `goal_fraction=0.40`
- `goal_distance=3.0`
- `decision_lookback=8`
- `regress_margin=0.5`
- `high_hold_calls=5`

## 原始结果

| 指标 | 数值 |
|---|---:|
| Episode 数 | 100 |
| SR | 0.560 |
| SPL | 0.520 |
| NE | 4.606 |
| 平均执行步数 | 69.57 |
| 每次推理平均视觉 token | 174.44 |
| Token p50 / p95 | 129 / 322 |
| 单次推理平均时延 | 218.81 ms |

阶段调用占比：MOVE `60.85%`，DECISION `15.81%`，GOAL `19.56%`，
HIGH_HOLD `3.78%`。64帧高预算调用占 `39.15%`。

## 结论

这是一轮**技术有效、成本匹配通过但性能 headroom 未证实的压力测试**。100个 episode
全部完成，无 OOM 或运行错误。R026 同集 Fixed F32 完成后，真实同集成本为 `170.36`，
所以 R024 的 `174.44` 只高 `2.39%`，在预先冻结的 `±3%` 成本线内。

与同集 F32 相比，Oracle 的 SR 同为 `0.560`，SPL 为 `+0.0226`，NE 为 `-1.7245m`。
20,000 次 episode 级 paired bootstrap 表明 SPL 的95% CI为 `[-0.0589, +0.1033]`，
NE 的95% CI为 `[-3.8787m, +0.1484m]`，均跨 0。因此不能宣称稳定性能提升。
下一步在同一100条 episode 上顺序执行 Normalized-Time 和 Random 对照，判断观察到的
路径变化是否超过非语义动态调度。

## 归档

- `log/`：100个 episode 的原始 `stats_*.json`
- `token_steps.jsonl`：3522次模型调用的逐步 token 与阶段轨迹
- `environment.txt`：运行环境快照
