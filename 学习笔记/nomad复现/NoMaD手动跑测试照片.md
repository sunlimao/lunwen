# NoMaD 手动跑测试照片操作手册

> 适用目录：`/root/nomad_test/`  
> 测试数据：`/root/nomad_test/nomad_rolling_test_v1/`  
> 更新日期：2026-07-21  
> 约定：只操作 `nomad_test`，不改其它项目

---

## 一、测试数据说明

| 路径 | 内容 |
|------|------|
| `nomad_rolling_test_v1/full_context/*.png` | **170 帧**时序图像（`000000.png`～`000169.png` 可用） |
| `nomad_rolling_test_v1/goal.png` | 目标图像（goal-conditioned 用） |
| `nomad_rolling_test_v1/metadata.yaml` | 场景元信息（Isaac Scout，640×480） |
| `visualnav-transformer-main/deployment/model_weights/nomad.pth` | 预训练权重（约 73MB） |

输出含义：

- **`num_samples=8`** → **8 条**候选规划路径  
- 每条路径 **8 个航点** `(x, y)`（相对坐标，单位约米）  
- 形状：`[8, 8, 2]`

---

## 二、每次开跑前：激活环境

SSH 登录云机后执行：

```bash
cd /root/nomad_test
source .venv/bin/activate

# 可选自检
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
# 期望: 2.6.0+cu124 True
```

若出现依赖报错，用国内源修复（**无需科学上网**）：

```bash
pip install 'huggingface_hub==0.16.4' wandb -i https://pypi.tuna.tsinghua.edu.cn/simple
python -c "from diffusers.schedulers.scheduling_ddpm import DDPMScheduler; print('ddpm_ok')"
```

---

## 三、方式 A：单帧窗口 → 导出 8 条路径（推荐先做）

用 `full_context` 中间一段 + `goal.png`，一次推理两种模式，结果落到固定目录。

### 3.1 确认脚本存在

```bash
ls -l /root/nomad_test/dump_rolling_paths.py
```

若不存在，把本仓库学习笔记里的 `_server_dump_rolling_paths.py` 上传为该文件，或向协助者索取。

### 3.2 执行

```bash
cd /root/nomad_test
source .venv/bin/activate
python dump_rolling_paths.py
```

### 3.3 查看结果

```bash
ls -lah /root/nomad_test/runs/rolling_path_results/
cat /root/nomad_test/runs/rolling_path_results/path_results.md
```

| 文件 | 说明 |
|------|------|
| `path_results.md` | 可读的 8 条路径航点表 |
| `path_results.json` | 同内容 JSON |
| `actions_goal_conditioned.npy` | 有目标，shape `[8,8,2]` |
| `actions_undirected.npy` | 无目标探索，shape `[8,8,2]` |
| `preview_goal_conditioned.jpg` | 路径叠加预览 |
| `preview_undirected.jpg` | 探索模式预览 |

用 Python 快速看数字：

```bash
python - <<'PY'
import numpy as np
a = np.load('/root/nomad_test/runs/rolling_path_results/actions_goal_conditioned.npy')
print('shape', a.shape)
for i in range(8):
    print(f'path{i}:', np.round(a[i], 3).tolist())
PY
```

---

## 四、方式 B：整段照片当「视频流」实时推理

把 `full_context` 合成 mp4，再跑实时脚本（模拟摄像头）。

### 4.1 合成测试视频（只需做一次）

```bash
cd /root/nomad_test
source .venv/bin/activate
mkdir -p datasets runs

python <<'PY'
import cv2
from pathlib import Path
ctx = Path('nomad_rolling_test_v1/full_context')
paths = sorted(ctx.glob('*.png'), key=lambda p: int(p.stem))
paths = [p for p in paths if int(p.stem) <= 169]
im0 = cv2.imread(str(paths[0]))
h, w = im0.shape[:2]
out = Path('datasets/rolling_full_context.mp4')
writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*'mp4v'), 10, (w, h))
for p in paths:
    im = cv2.imread(str(p))
    if im is not None:
        writer.write(im)
writer.release()
print('wrote', out, 'frames', len(paths))
PY
```

### 4.2 有目标图（goal-conditioned）+ 8 条路径

```bash
cd /root/nomad_test
source .venv/bin/activate

python nomad_live_camera.py \
  --source /root/nomad_test/datasets/rolling_full_context.mp4 \
  --num-samples 8 \
  --goal /root/nomad_test/nomad_rolling_test_v1/goal.png \
  --headless \
  --max-frames 50 \
  --infer-every 5 \
  --save-dir /root/nomad_test/runs/rolling_goal
```

### 4.3 无目标探索（undirected）+ 8 条路径

```bash
python nomad_live_camera.py \
  --source /root/nomad_test/datasets/rolling_full_context.mp4 \
  --num-samples 8 \
  --headless \
  --max-frames 50 \
  --infer-every 5 \
  --save-dir /root/nomad_test/runs/rolling_explore
```

### 4.4 看输出

```bash
ls -lah /root/nomad_test/runs/rolling_goal/
# preview.jpg  live_out.mp4  last_actions.npy
```

`last_actions.npy` 即最后一次推理的 `[8, 8, 2]`。

---

## 五、方式 C：真摄像头（本机有摄像头时）

> 当前算力云机通常 **没有** `/dev/video*`。云机上 `--source 0` 会失败，属正常。

### 云机有 USB 摄像头时

```bash
# 先查设备
ls /dev/video*

python nomad_live_camera.py \
  --source 0 \
  --num-samples 8 \
  --save-dir /root/nomad_test/runs/live_camera
# 有桌面窗口时可按 q 退出；无桌面加 --headless
```

### 本机摄像头推到云机（RTSP，可选）

1. Windows 用 OBS / ffmpeg 推流到 `rtsp://...`  
2. 云机：

```bash
python nomad_live_camera.py \
  --source 'rtsp://你的地址' \
  --num-samples 8 \
  --headless \
  --save-dir /root/nomad_test/runs/live_rtsp
```

---

## 六、常用参数

| 参数 | 含义 | 建议 |
|------|------|------|
| `--source` | `0` / 视频路径 / RTSP | 测试图用合成 mp4 |
| `--num-samples` | 候选路径条数 | **8** |
| `--goal` | 目标图路径 | 有则目标导航；省略则探索 |
| `--headless` | 不弹窗，只写文件 | 云机 SSH 建议加 |
| `--max-frames` | 最多处理帧数 | 试跑用 30～50 |
| `--infer-every` | 每 N 帧推理一次 | 5 可提速 |
| `--save-dir` | 输出目录 | 放在 `runs/` 下 |

---

## 七、一键最短命令（复制即用）

```bash
cd /root/nomad_test && source .venv/bin/activate

# 1) 单次导出 8 条路径（含 goal / 探索两种）
python dump_rolling_paths.py
cat runs/rolling_path_results/path_results.md

# 2) 或：视频流式跑 50 帧（需已生成 datasets/rolling_full_context.mp4）
python nomad_live_camera.py \
  --source datasets/rolling_full_context.mp4 \
  --num-samples 8 \
  --goal nomad_rolling_test_v1/goal.png \
  --headless --max-frames 50 --infer-every 5 \
  --save-dir runs/rolling_goal
```

---

## 八、结果怎么读

- `x`：大致前方距离（米）  
- `y`：左右偏移（米，符号约定与训练一致）  
- **路径 0** 在预览图里画得最粗，可当作默认选中轨  
- 有 `goal.png` 时路径更收束；无 goal 时 8 条更分散（路口多模态）

本地可用 SFTP 拉回：

- 云机：`/root/nomad_test/runs/rolling_path_results/`  
- 或：`/root/nomad_test/runs/rolling_goal/preview.jpg`

---

## 九、需要科学上网的情况（提前说明）

| 操作 | 要不要翻墙 |
|------|------------|
| 跑上述测试（权重已在 `model_weights/nomad.pth`） | **不需要** |
| `pip` 装清华源依赖 | **不需要** |
| 重新从 Google Drive 下权重 | **需要**（本机翻墙后上传） |

---

*脚本位置：`nomad_live_camera.py`、`dump_rolling_paths.py`（由 `_server_dump_rolling_paths.py` 部署）*
