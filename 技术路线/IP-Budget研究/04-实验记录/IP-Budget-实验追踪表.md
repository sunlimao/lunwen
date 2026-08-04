# IP-Budget 实验追踪表

> **创建日期**：2026-08-01  
> **状态值**：`TODO` / `RUNNING` / `DONE` / `FAILED` / `BLOCKED` / `CUT`  
> **规则**：每次运行前先登记；运行后填写配置路径、日志路径、commit、GPU小时与结论，不覆盖失败记录。

| Run ID | 里程碑 | 目的 | 系统/变体 | Split / Episode | 核心指标 | 优先级 | 状态 | 备注 |
|--------|--------|------|-----------|-----------------|----------|--------|------|------|
| R000 | M0 | 硬件与磁盘检查 | L40/CUDA11.8 | N/A | GPU/VRAM/磁盘 | MUST | DONE | L40约46GB可用；数据盘约49GB可用 |
| R001 | M0 | SSH公钥免密接入 | 临时Ed25519公钥 | N/A | 免密连接 | MUST | DONE | 无需重启；公钥写入authorized_keys后连接通过 |
| R002 | M0 | 环境版本锁定 | Habitat-Sim/Lab 0.1.7 | N/A | import/version | MUST | DONE | 核心导入与FlashAttention GPU实测通过 |
| R003 | M0 | 官方离线样例 | Uni-NaVid官方视频 | vln_1 + tracking_1 | 动作输出/峰值显存 | MUST | DONE | 两组均exit 0；峰值约15.9GB，稳定推理约0.17–0.21s/帧 |
| R004 | M1 | 单episode冒烟 | Original Merging | R2R-CE smoke-1 | SR/SPL/NE/视频 | MUST | DONE | 链路通过；episode 1未成功，峰值16542 MiB；末回合GIF未刷新 |
| R005 | M1 | 5 episode稳定性 | Original Merging | 固定smoke-5 | OOM/显存/指标 | MUST | DONE | exit 0；5份指标+5 GIF；峰值18198 MiB；无OOM |
| R006 | M1 | 纯观测token日志 | Original + logging only | 固定smoke-5 | Current/Short/Long/Total | MUST | DONE | control/tokenlog指标逐字段一致；176次调用；Total均值203.73、峰值321 |
| R007 | M1 | 4090可行性判断 | Original Merging | 同smoke-5 | Peak VRAM/稳定性 | OPTIONAL | DONE | exit 0；峰值18143 MiB；5/5产物；4090迁移通过 |
| R010 | M2 | 固定预算基准 | F64 | calibration-30/50 | SR/SPL/Avg Tokens | MUST | TODO | 原始窗口参考 |
| R011 | M2 | 固定预算扫描 | F32 | 同episode | SR/SPL/Avg Tokens | MUST | TODO | 中预算 |
| R012 | M2 | 固定预算扫描 | F16 | 同episode | SR/SPL/Avg Tokens | MUST | TODO | 低预算 |
| R013 | M2 | 补充固定预算点 | F48 | 同episode | Pareto | OPTIONAL | TODO | 趋势需要时补 |
| R014 | M2 | 补充固定预算点 | F8 | 同episode | Pareto | OPTIONAL | TODO | 激进压缩点 |
| R020 | M3 | 时间调度对照 | Normalized-Time | calibration-30/50 | SR/SPL/Avg Tokens | MUST | TODO | 匹配Oracle平均预算±3% |
| R021 | M3 | 动态性对照 | Random-Dynamic | 同episode | SR/SPL/切换频率 | MUST | TODO | 匹配高预算占比与切换频率 |
| R022 | M3 | Oracle冒烟 | Reference-Path Oracle | smoke-5 | 标签分布/泄漏检查 | MUST | TODO | 只验证实现 |
| R023 | M3 | Oracle Headroom | Online-Replan Oracle | calibration-30/50 | SR/SPL/Avg Tokens | MUST | TODO | 先看趋势 |
| R024 | M3 | Oracle Kill Test | Online-Replan Oracle | calibration约100 | paired结果/CI | MUST | TODO | Kill Test 1 |
| R025 | M3 | 反向证伪 | Reverse-Oracle | 同episode | SR/SPL | OPTIONAL | TODO | 验证高预算位置的重要性 |
| R030 | M4 | 可部署方法 | A0 + M1 | calibration约100 | SR/SPL/tokens/latency | MUST | TODO | E3通过后启动 |
| R031 | M4 | 语义反事实 | Shuffled Stage | 同episode | SR/SPL | MUST | TODO | 应较M1退化 |
| R032 | M4 | safety消融 | M1 w/o safety floor | 同episode | SR/SPL/失败类型 | MUST | TODO | 组件必要性 |
| R033 | M4 | anchor消融 | M1 w/o completed anchors | 同episode | SR/SPL | MUST | TODO | 组件必要性 |
| R034 | M4 | 阶段保持时间 | hold={0,3,5} | calibration子集 | 抖动/延迟/SR | OPTIONAL | TODO | 仅在抖动明显时 |
| R035 | M4 | A1决策 | 小进度头 | calibration | stage诊断/M1收益 | OPTIONAL | TODO | 仅Oracle有效且A0成瓶颈时 |
| R040 | M5 | 正式主表 | 全部必需方法 | frozen val-unseen | SR/SPL/tokens/latency | MUST | TODO | 冻结后一次性运行 |
| R041 | M5 | 统计置信度 | paired bootstrap | R040结果 | 95% CI | MUST | TODO | episode级配对 |
| R042 | M5 | 失败分析 | Fixed/Oracle/M1 | R040结果 | 失败类别 | MUST | TODO | 转弯/漏检/循环/早停/超时 |
| R043 | M5 | Recency对照 | BATS-style | frozen split | Pareto | SHOULD | TODO | 近期偏置强基线 |
| R044 | M5 | RxR补充 | 最佳方法 | 预固定子集 | SR/SPL/tokens | OPTIONAL | TODO | 不延误主稿 |

## 当前运行记录

### R000：硬件与磁盘检查

```text
Date: 2026-08-01
GPU: NVIDIA L40
VRAM: 46068 MiB
Driver: 580.126.09
Image CUDA toolkit: 11.8
Data disk: /root/gpufree-data, ~49GB available
System disk: /, 30GB
Result: PASS
```

### R001：SSH公钥免密接入

```text
Date: 2026-08-01
Public key label: codex-uninavid-setup
First connection result: Permission denied (publickey,password)
Resolution: public key appended to /root/.ssh/authorized_keys; no restart required.
Final result: PASS (BatchMode public-key SSH).
```

### R002：环境版本锁定

```text
Date: 2026-08-01
Python: 3.8.20
Habitat-Sim/Lab: 0.1.7
PyTorch/TorchVision: 2.0.1+cu117 / 0.15.2
FlashAttention: 2.5.9.post1
GPU operator test: PASS on NVIDIA L40
Additional compatibility pins: tokenizers 0.13.3, OpenCV 4.8.1.78,
lmdb 1.4.1, gym 0.17.3, numpy 1.23.5
Result: PASS
```

### R003：官方离线样例

```text
Date: 2026-08-01
Model: uninavid-7b-full-224-video-fps-1-grid-2
Vision tower: eva_vit_g.pth
vln_1: 36 frames, 42.40s total, 15983 MiB peak VRAM, exit 0
tracking_1: 31 frames, 40.16s total, 15927 MiB peak VRAM, exit 0
Steady per-frame inference: approximately 0.17–0.21s
Artifacts: 04-实验记录/R003-offline-smoke/
Result: PASS
```

### R004：R2R-CE 单 Episode 冒烟

```text
Date: 2026-08-03
Split / episode: val_seen / 1
Scene: s8pcmisQ38h
Exit code: 0
Wall time: 74.09s (episode loop 20.74s after model initialization)
Peak VRAM / GPU utilization: 16542 MiB / 91%
Peak power: 147.53 W
Max CPU RSS: 12159236 KB (~11.6 GiB)
Metrics: path_length=8.0713, distance_to_goal=16.3488,
         oracle_success=0, success=0, SPL=0
Artifacts: 04-实验记录/R004-smoke1/artifacts/
Result: TECHNICAL PASS. The full simulator-model-action-metrics loop works.
Interpretation: one failed navigation episode is not a baseline reproduction result.
Known output issue: upstream agent flushes a GIF on the next reset, so a one-episode
run leaves the final GIF unwritten. Metrics and actions are unaffected.
```

### R005：L40 五 Episode 稳定性测试

```text
Date: 2026-08-03
Split / episodes: val_seen / 1,2,3,4,5
Exit code: 0
Artifacts: 5 stats JSON + 5 GIF
Peak VRAM / GPU utilization: 18198 MiB / 93%
Wall time: 3:38.69
SR / mean SPL: 0.8 / 0.7946907479
OOM / traceback: none
Result: TECHNICAL PASS. This is a five-episode pilot, not a formal baseline result.
```

### R007：RTX 4090 迁移验证

```text
Date: 2026-08-04
GPU: NVIDIA GeForce RTX 4090, 24564 MiB
Split / episodes: val_seen / 1,2,3,4,5
Exit code: 0
Artifacts: 5 stats JSON + 5 GIF
Peak VRAM / GPU utilization: 18143 MiB / 94%
Wall time: 4:15.66
SR / mean SPL: 0.4 / 0.3895620303
OOM / traceback: none
Result: MIGRATION PASS. Continue single-environment inference experiments on 4090.
Important: R005 and R007 differ in actions/metrics despite NumPy seed 42; do not
interpret the pilot SR/SPL difference as a GPU accuracy effect.
```

### R006：纯观测 Token 日志与成对验证

```text
Date: 2026-08-04
GPU: NVIDIA GeForce RTX 4090
Variants: control / tokenlog
Episodes: 1,2,3,4,5 (Habitat internal iteration order)
Exit codes: 0 / 0
Paired stats exact equality: TRUE
Model invocations logged: 176
Current / Short / Long tokens: 64 / 4--256 / 0--1
Total visual tokens: mean 203.73, p50 204, p95 321, peak 321
Post-warmup inference latency: mean 206.08ms, p50 205.54ms, p95 234.71ms
Peak VRAM: 18143 MiB
Result: PASS. Read-only token instrumentation did not alter paired navigation results.
Boundary: smoke trajectories barely cross 64 frames, so long-memory behavior still
requires calibration-scale observation.
```
