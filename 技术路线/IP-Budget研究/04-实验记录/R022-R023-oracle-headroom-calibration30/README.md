# E3 Oracle Headroom：calibration-30

> 日期：2026-08-08  
> 硬件：单卡 NVIDIA GeForce RTX 4090（24GB）  
> 数据：R2R-CE `val_seen`，固定 episode ID `1..30`  
> 状态：**校准 Go 信号**；仍需约100个固定 episode 的 Kill Test，不能作为最终论文结论。

## 冻结 Oracle 规则

- 仅以当前和历史 `distance_to_goal` 派生内部阶段，不向 Uni-NaVid 输入坐标、目标方向、最短路径方向或正确动作；
- `MOVE=B16`；`GOAL/DECISION=B64`；
- `GOAL`：剩余距离小于 `max(3m, 0.40 * 初始距离)`；
- `DECISION`：当前距离较最近8个环境步的历史最小距离恶化至少 `0.5m`；
- 高预算至少保持5次模型调用。

## 同成本结果

| 变体 | SR | SPL | NE | Avg Total Tokens | 相对F32 token差异 | Avg Steps |
|---|---:|---:|---:|---:|---:|---:|
| Fixed F32 | 0.533 | 0.494 | 5.882 | 166.8 | 0.0% | 77.9 |
| Normalized-Time | 0.467 | 0.426 | 5.440 | 170.6 | +2.3% | 77.9 |
| Random-Dynamic | 0.567 | 0.506 | 5.380 | 165.0 | -1.1% | 72.8 |
| Oracle Online-Replan | **0.633** | **0.586** | **3.874** | 162.2 | -2.8% | 65.0 |

Oracle 相对最强的当前动态对照 Random-Dynamic：SR +6.7pp、SPL +7.9pp；且 token 成本仍在
F32 目标的 ±3% 内。Oracle 调用阶段分布为 MOVE=693、DECISION=78、GOAL=196、HIGH_HOLD=21。

## 判定

**校准阶段 Go。** 预先规定的门槛是：同成本下 Oracle 比 Fixed/Time 至少恢复约 1–2pp SR，
或呈现稳定更优趋势；当前 30 episode 结果满足，并且还超过了有效 Random-Dynamic 对照。

但这只说明“值得继续”，不证明论文主张：样本量小、`val_seen` 用于开发、存在模型采样随机性，
尚未完成 paired bootstrap、多 seed 或冻结后的 `val_unseen`。下一步为 R024：在规则冻结后扩展至
约100个固定 calibration episode；若优势不能保持，则执行 Pivot，不开发 M1。

## 原始产物

- [R022 成本偏低校准归档](../R022-oracle-smoke5-failed-cost-low/)
- [R022b 成本匹配 smoke](../R022b-oracle-smoke5/)
- [R023 Oracle calibration](../R023-oracle-calibration30/)
