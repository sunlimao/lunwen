# R004 Uni-NaVid VLN-CE 单 Episode 冒烟

> 日期：2026-08-03  
> 状态：`DONE`  
> 目的：验证 Matterport3D、R2R-CE、Habitat 与 Uni-NaVid 的单 episode 闭环。

## 固定样本

| 项目 | 取值 |
|------|------|
| Split | `val_seen` |
| Episode ID | `1` |
| Episode序号 | `0 / 778` |
| Scene | `s8pcmisQ38h` |
| Scene文件 | `mp3d/s8pcmisQ38h/s8pcmisQ38h.glb` |
| 模型 | `uninavid-7b-full-224-video-fps-1-grid-2` |
| 变体 | 官方 Original Online Visual Token Merging |

选择 `val_seen` 作为冒烟划分，避免在 `val_unseen` 上进行环境调试。自定义薄封装按 `episode_id == "1"` 精确筛选，评估循环仍调用官方 `evaluate_agent`。

## 必须产物

- [x] `stats_1.json`：distance-to-goal、success、SPL、path length、oracle success。
- [ ] episode视频：官方 agent 只在下一次 `reset()` 时写出上一回合 GIF，单回合结束后没有下一次 reset，因此未刷新；不影响动作或指标。
- [x] `run.log`、`environment.txt`、`exit_code`。
- [x] `gpu.csv` 与峰值显存。
- [x] 原始产物已同步到 `artifacts/`。

## 对4090迁移的贡献

R004只提供单episode峰值显存与闭环可运行性，不单独做迁移决定。只有R005连续5个episode无OOM、无显存上涨，且峰值约不超过18–19GB，才进入同smoke-5的4090复测。

## 结果

| 项目 | 结果 |
|------|------|
| 退出码 | `0` |
| 总墙钟时间 | `74.09 s` |
| 模型初始化后 episode 循环 | `20.74 s` |
| 峰值显存 | `16542 MiB` |
| 峰值 GPU 利用率 | `91%` |
| 最大 CPU RSS | `12159236 KB`，约 `11.6 GiB` |
| path length | `8.0713` |
| distance to goal | `16.3488` |
| oracle success / success / SPL | `0 / 0 / 0` |

## 结论

R004 为**技术通过**：Matterport3D 场景、Habitat-Sim GPU 渲染、Uni-NaVid 推理、动作闭环和指标落盘全部正常。episode 1 没有导航成功，只能说明这个个例失败，不能据此判断官方模型复现失败或方法效果。

L40 峰值显存约 `16.5 GB`，初步落入 24 GB 显卡可承载区间；是否迁移到 RTX 4090 仍等待 R005 连续五回合验证显存不增长、无 OOM。

## 环境修复

容器内 CUDA 虚拟设备正常，但 Habitat-Sim 0.1.7 的 EGL 需要显式使用系统 GLVND：

```bash
export DISPLAY=
export __EGL_VENDOR_LIBRARY_FILENAMES=/usr/share/glvnd/egl_vendor.d/10_nvidia.json
export LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libEGL.so.1:/usr/lib/x86_64-linux-gnu/libGLdispatch.so.0
```

## 完成清单

- [x] R2R-CE episode与GT文件存在。
- [x] 固定 smoke-1 episode和场景ID。
- [x] 生成独立任务配置与运行脚本。
- [x] 下载并校验 `mp3d_habitat.zip`。
- [x] 只解压 90 个 `.glb` 与 90 个 `.navmesh`，约 6.0 GB。
- [x] 场景加载、RGB 渲染与 geodesic distance 预检。
- [x] 执行 R004。
