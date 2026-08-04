# R003 Uni-NaVid官方离线样例

> 日期：2026-08-01  
> 目的：在进入Habitat闭环前，验证官方权重、视觉塔、在线视觉Token合并和GPU推理链路。  
> 结论：`PASS`

## 固定环境

| 项目 | 取值 |
|------|------|
| GPU | NVIDIA L40 46GB |
| Python | 3.8.20 |
| PyTorch | 2.0.1+cu117 |
| FlashAttention | 2.5.9.post1 |
| Uni-NaVid commit | `79ef5ea3fea14c205342d1ab070563d84c7a966a` |
| 模型 | `uninavid-7b-full-224-video-fps-1-grid-2` |
| 视觉塔 | `eva_vit_g.pth` |
| `run_type` | `eval`，启用官方Online Visual Token Merging |

## 结果

| 样例 | 帧数 | 总耗时 | 最后一步推理 | 峰值显存 | 峰值GPU利用率 | 峰值功耗 | 输出 |
|------|------|--------|--------------|----------|---------------|----------|------|
| `vln_1` | 36 | 42.40s | 0.208s | 15,983MiB | 91% | 232.11W | `vln_1/result.gif` |
| `tracking_1` | 31 | 40.16s | 0.194s | 15,927MiB | 96% | 219.41W | `tracking_1/result.gif` |

说明：总耗时包含约15秒的两片权重加载。首步含CUDA预热；稳定推理约0.17至0.21秒/帧，接近官方README所述约5Hz。

## 对硬件决策的意义

- 两组样例峰值均低于16GB，24GB RTX 4090具有约8GB显存余量。
- 这只证明官方离线单样例推理可放入4090，不等价于Habitat闭环、并行环境或训练也一定可放入。
- 在R004/R005用 `NUM_ENVIRONMENTS=1` 完成闭环峰值测量后，再正式决定是否从L40切换4090。

## 审计材料

- `vln_1/run.log`、`tracking_1/run.log`：模型加载、逐步耗时与GNU time统计。
- `vln_1/gpu.csv`、`tracking_1/gpu.csv`：每秒显存、利用率和功耗采样。
- 两个 `exit_code` 均为0。
- `vln_1/result.gif`、`tracking_1/result.gif`：官方脚本生成的逐帧动作可视化。

## 尚未证明

- 尚未运行MP3D/R2R-CE闭环，因此没有SR、SPL、NE等导航指标。
- 尚未验证IP-Budget任何新方法或Oracle Headroom。
- 官方加载日志存在视觉塔权重重复/未使用提示，但EVA视觉塔随后正常初始化，两个完整样例均成功；进入代码改造前需确认该提示是仓库既有行为。

## 下一步

1. 准备R2R-CE episode数据与Matterport3D场景数据。
2. 修改配置为本机数据路径，固定单episode。
3. 执行R004，记录SR/SPL/NE、轨迹视频、显存与崩溃信息。
4. R004通过后执行固定5 episode的R005，再决定是否切换4090。
