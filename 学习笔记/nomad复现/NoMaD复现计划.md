# NoMaD 复现计划：相机实时视频 → 路径规划

> **论文**：NoMaD: Goal Masked Diffusion Policies for Navigation and Exploration (arXiv:2310.07896)  
> **项目页**：[general-navigation-models.github.io/nomad](https://general-navigation-models.github.io/nomad/)  
> **官方代码**：[robodhruv/visualnav-transformer](https://github.com/robodhruv/visualnav-transformer)  
> **制定时间**：2026-07-21  
> **最后盘点**：2026-07-21（对照云机 `/root/nomad_test/`）  
> **目标**：在算力自由云机上跑通预训练 NoMaD，实现「相机实时 RGB → 模型推理 → 路径/航点规划」闭环

---

## 〇−1、当前云机盘点（`/root/nomad_test/`）

### 已有

| 项 | 路径/说明 | 状态 |
|----|-----------|------|
| 官方导航代码 | `visualnav-transformer-main/`（及 zip） | ✅ 已下载解压 |
| diffusion_policy | `diffusion_policy_main/`（及 zip） | ✅ 已下载解压 |
| 自写试验目录 | `nomad_live_input_v1/`、`nomad_rolling_test_v1/` | ✅ 有尝试痕迹 |
| 算力 | RTX 4090 / 14C / 50GB | ✅ |
| 旁路资产 | `~/scout_ws*`、`isaac*`、仿真相机测试目录 | ✅ 可后续接真机/仿真，**非 NoMaD 必需** |

### 缺 / 未确认（按优先级）

| 优先级 | 缺什么 | 为何卡进度 | 怎么补 |
|--------|--------|------------|--------|
| **P0-1 🔴** | **NoMaD 预训练权重 `*.pth`** | 没权重只能训或空跑；截图里看不到 `model_weights/` | [Google Drive](https://drive.google.com/drive/folders/1a9yWR2iooXFAqjQHetz263--4_2FFggg) 下载后放到 `visualnav-transformer-main/deployment/model_weights/`，改 `models.yaml` |
| **P0-2 🔴** | **conda 环境 + `pip install -e`** | 目录里没有 env；未安装则 import 必挂 | `conda env create -f train/train_environment.yml`；对 `train/` 与 `diffusion_policy_main/` 分别 `pip install -e .` |
| **P0-3 🟡** | **一次成功的前向冒烟** | 有代码≠能推理 | `torch.cuda.is_available()` → 加载 ckpt → 假输入出 8 航点 |
| **P1 🟡** | **稳定实时闭环脚本** | 有 `live_input`/`rolling_test` 目录，但不知是否已出航点画面 | 对齐 5 帧×96×96 + goal mask，画轨迹并录 demo |
| **P2 ⚪** | 拓扑图 / rosbag / navigate 全流程 | 截图无 `topomaps/`、`bags/` | 有视频后再做；非本周必须 |
| **P2 ⚪** | 大规模训练数据 | 无 RECON 等 | **先不要下**；预训练够用 |
| **可选** | ROS Noetic + usb_cam | 官方 navigate.sh 依赖 | 云机 demo 用 OpenCV 即可；临港再接 `scout_ws` |

### 建议立刻在云机跑的自检

```bash
cd /root/nomad_test
nvidia-smi
# 有无权重
find . -name "*.pth" -o -name "*nomad*" 2>/dev/null | head -50
# 环境是否存在
conda env list | grep -E "vint|nomad"
# 包是否可 import（激活环境后）
python -c "import torch; print(torch.cuda.is_available())"
```

**一句话结论（2026-07-21 23:00 更新）**：

| 项 | 状态 |
|----|------|
| `/root/nomad_test/.venv`（torch 2.6.0+cu124，国内镜像） | ✅ 已就绪，CUDA 可用 |
| `vint_train` + `diffusion_policy` 可 import | ✅ |
| **预训练 `nomad.pth`** | ❌ 云机无法访问 Google Drive，需本机科学上网下载后上传 |
| 实时相机闭环 | ⏳ 等权重 |

**权重下载约定（本机 → 云机）**：见下文「〇−2」。

### 〇−2、权重：本机科学上网下载 → 我帮上传

云机访问 `drive.google.com` 报 `Network is unreachable`，**只能本机翻墙下载**。

1. 打开（需科学上网）：  
   https://drive.google.com/drive/folders/1a9yWR2iooXFAqjQHetz263--4_2FFggg  
2. **至少下载** `nomad.pth`（vint/gnm 可暂不下）  
3. 建议放到：  
   `D:\华东师范大学\无人系统\论文\学习笔记\nomad复现\weights\nomad.pth`  
4. 回消息告知：**完整路径 + 文件大小**  
5. 我 SFTP 传到：  
   `/root/nomad_test/visualnav-transformer-main/deployment/model_weights/nomad.pth`  
   （只动 `nomad_test`，不碰其它项目）

传完后继续：加载权重冒烟 → 相机/视频实时航点 demo。

---

## 〇、你的算力与目标匹配度

| 资源 | 你的配置 | 结论 |
|------|----------|------|
| GPU | RTX 4090 × 1 | **绰绰有余**（NoMaD 仅约 19M 参数，Jetson Orin 都能跑） |
| CPU | 14 核 | 够用（数据采集/拓扑图构建/多进程 ROS） |
| 内存 | 50 GB | 够用（推理 <4GB；若微调 batch=256 也轻松） |
| 系统盘 `/` | 代码、环境、权重 | **放这里**（关机不丢，可随镜像保存） |
| 数据盘 `/root/gpufree-data` | 大数据集、rosbag、拓扑图 | **放这里**（IO 快，但不随镜像保存） |

**建议路径约定**（云机上）：

```text
/root/nomad/                          # 系统盘：代码 + conda + 权重
├── visualnav-transformer/            # 官方仓库
├── diffusion_policy/                 # 依赖包
└── checkpoints/                      # 预训练权重软链或拷贝

/root/gpufree-data/nomad/             # 数据盘：大数据与运行产物
├── datasets/                         # （可选）训练数据
├── bags/                             # rosbag / 采集视频
├── topomaps/                         # 拓扑地图图像节点
└── runs/                             # 推理可视化、日志
```

---

## 一、论文要点（复现相关）

### 1.1 做什么

NoMaD 用**一个**扩散策略同时做两件事：

| 模式 | Goal Mask `m` | 行为 |
|------|---------------|------|
| 目标导航（goal-conditioned） | `m = 0` | 给定目标图像，规划朝目标前进的动作序列 |
| 无向探索（undirected） | `m = 1` | 不给目标，在路口等处给出**多模态**安全动作，配合拓扑图做探索 |

长距离依赖：**拓扑图记忆 M + 高层规划**（与 ViKiNG / ViNT 同类框架），局部动作由 NoMaD 扩散策略给出。

### 1.2 模型规格（部署时要对齐）

| 项 | 值 |
|----|-----|
| 参数量 | ≈ 19M（约为 Subgoal Diffusion 的 1/15） |
| 视觉编码 | EfficientNet-B0 → 256-D token |
| 时序 | 过去 **P=5** 帧 RGB，`96×96×3` |
| Transformer | 4 layers, 4 heads |
| 扩散 | 条件 U-Net（1D），**K=10** 步去噪 |
| 输出 | 未来 **H=8** 个航点/动作 |
| 训练数据 | GNM + SACSoN 等异构真机数据 |

### 1.3 与你目标的对应关系

```text
相机实时视频流
    ↓ 抽帧 / 维护最近 5 帧窗口（resize → 96×96）
NoMaD 推理（CUDA）
    ↓ 输出未来 8 步相对航点 (x, y) 或等效动作
路径可视化 / 下发底盘速度（PD / 差速控制）
```

官方部署默认走 **ROS + usb_cam + navigate.py / explore.py**；云机上若暂无真机，可先做 **「OpenCV 摄像头 / 视频文件 → 离线/在线推理 → 航点可视化」**，再接到临港机器人。

---

## 二、复现分阶段路线（推荐）

按「先能跑、再实时、最后上车」推进，避免一上来绑死 ROS+真机。

| 阶段 | 内容 | 预计耗时 | 成功标准 |
|------|------|----------|----------|
| **P0** | 环境 + 预训练权重 + 单图/短视频前向推理 | 0.5–1 天 | GPU 上输出 8 步航点，无报错 |
| **P1** | 相机/视频实时循环 + 可视化路径 | 1–2 天 | 摄像头画面叠加预测轨迹，≥5–10 Hz |
| **P2** | 拓扑图导航闭环（goal 图像） | 1–2 天 | `create_topomap` → `navigate` 流程跑通（可用录制视频模拟） |
| **P3** | 无向探索模式（NoMaD only） | 0.5–1 天 | `explore` 模式：mask 掉 goal，航点多模态合理 |
| **P4** | （可选）微调 / 临港真机 ROS 适配 | 按需 | `robot.yaml` 改话题与限速，真机跟航点 |

**本周可交付建议**：先完成 **P0 + P1**（云机摄像头或上传走廊视频），作为「实时视觉路径规划」演示；P2/P3 作为下周或临港周末任务。

---

## 三、P0：环境搭建与权重（云机）

### 3.1 系统检查

```bash
nvidia-smi
python3 --version   # 建议 3.8–3.10
df -h / /root/gpufree-data
```

### 3.2 克隆仓库与依赖

```bash
mkdir -p /root/nomad && cd /root/nomad
git clone https://github.com/robodhruv/visualnav-transformer.git
cd visualnav-transformer

# 训练环境（也含推理常用包）
conda env create -f train/train_environment.yml
conda activate vint_train
pip install -e train/

# NoMaD 依赖 diffusion_policy
cd /root/nomad
git clone https://github.com/real-stanford/diffusion_policy.git
pip install -e diffusion_policy/
```

若只做部署推理，也可用官方部署环境：

```bash
cd /root/nomad/visualnav-transformer
conda env create -f deployment/deployment_environment.yaml
conda activate vint_deployment
pip install -e train/
# 同样需要 diffusion_policy
```

### 3.3 下载预训练权重

官方 Google Drive：[Pre-Trained Models](https://drive.google.com/drive/folders/1a9yWR2iooXFAqjQHetz263--4_2FFggg)

```bash
mkdir -p /root/nomad/visualnav-transformer/deployment/model_weights
# 将 nomad 对应 *.pth 放到 model_weights/
# 并核对 deployment/config/models.yaml 中的 ckpt_path / config_path
```

云机若不便网页下载，可用 `gdown`：

```bash
pip install gdown
# 按 Drive 文件 ID 下载（以仓库 models.yaml 中标注的文件为准）
```

### 3.4 冒烟测试清单

- [ ] `import torch; torch.cuda.is_available()` → True  
- [ ] 能加载 NoMaD checkpoint  
- [ ] 随机 `5×3×96×96` 观测张量前向，得到 `(8, 2)` 量级航点输出  
- [ ] 记录单次推理耗时（4090 上通常远快于 10 步扩散的实时需求）

---

## 四、P1：相机实时视频 → 路径规划（核心）

### 4.1 推荐架构（云机无底盘时）

官方脚本假设 ROS 话题 `/usb_cam/image_raw`。云机上更轻的做法：

```text
┌─────────────┐    RGB帧     ┌──────────────────┐    航点    ┌──────────────┐
│ OpenCV /    │ ───────────► │ observation      │ ─────────► │ 可视化 /     │
│ 视频文件 /  │  维护5帧队列  │ buffer + NoMaD   │  8×(x,y)   │ 日志 / 假控  │
│ RTSP 拉流   │              │ (goal 可选)      │            │              │
└─────────────┘              └──────────────────┘            └──────────────┘
```

**输入约定（必须对齐训练）**：

1. 前视 RGB，尽量水平、畸变不大  
2. 维护最近 **5** 帧（不足时用第一帧填充）  
3. 每帧 resize 到 **96×96**，归一化方式与仓库预处理一致  
4. 有目标图时：另输入一张 goal RGB（同尺寸处理），`m=0`  
5. 无目标探索：`m=1`，不喂 goal  

**输出用途**：

- 短期路径：把 8 个相对航点画到 BEV / 图像下方  
- 控制（有底盘时）：取第 1–2 个航点，用 PD 转成线速度/角速度（官方 `pd_controller.py`）

### 4.2 相机接入方式（三选一）

| 方式 | 适用 | 做法 |
|------|------|------|
| A. 本机 USB / 虚拟摄像头 | 云桌面有摄像头透传 | `cv2.VideoCapture(0)` |
| B. 上传视频文件 | 先验证算法 | `cv2.VideoCapture("corridor.mp4")` |
| C. 局域网 RTSP / 手机推流 | 真实「远程相机」 | OpenCV 读 RTSP URL |

**建议顺序**：B → A/C。先用一段走廊录屏证明闭环，再接真相机。

### 4.3 实时循环伪代码

```python
# 示意：具体 API 以仓库 vint_train / deployment 中 NoMaD 加载代码为准
buffer = deque(maxlen=5)

while True:
    ok, frame = cap.read()
    if not ok:
        break
    rgb = preprocess(frame)          # BGR→RGB, resize 96x96, normalize
    buffer.append(rgb)
    while len(buffer) < 5:
        buffer.appendleft(buffer[0])

    obs = stack(buffer)              # [5, 3, 96, 96]
    waypoints = nomad.predict(
        obs,
        goal=goal_img_or_None,
        mask_goal=(goal is None),
        num_samples=1,               # 探索时可 >1 看多模态
    )                                # → [8, 2] 相对坐标

    draw_trajectory(frame, waypoints)
    cv2.imshow("NoMaD", frame)
    # 有底盘：publish_waypoint(waypoints[0]) 或 pd_controller
```

### 4.4 帧率与延迟经验值（4090）

| 环节 | 粗估 |
|------|------|
| 预处理 + 5 帧堆叠 | < 2 ms |
| NoMaD 10-step 扩散推理 | 通常几十 ms 量级（需实测） |
| 可视化 | < 5 ms |
| **目标实时性** | **≥ 5 Hz 即可实用**；4090 冲 10–20 Hz 很现实 |

若偏慢：减少可视化、固定 `num_samples=1`、确认 `torch.inference_mode()` + FP16（可选）。

### 4.5 与官方 ROS 部署的对应

当你在临港有 LoCoBot / TurtleBot / 其他 ROS 底盘时，直接用官方流程：

```bash
cd /root/nomad/visualnav-transformer/deployment/src

# 1) 采集环境轨迹（遥控走一圈）
./record_bag.sh my_env

# 2) 生成拓扑图节点图像
./create_topomap.sh my_topomap <bag_filename>

# 3) 目标导航（拓扑图 + NoMaD）
./navigate.sh "--model nomad --dir my_topomap"

# 4) 无向探索（仅 NoMaD）
./explore.sh "--model nomad"   # 仓库中脚本名以实际文件为准：explore.sh / exploration.sh
```

云机阶段可把 `usb_cam` 换成「发布本地摄像头到 `/usb_cam/image_raw`」的节点，或改 `navigate.py` 读 OpenCV，少改控制逻辑。

---

## 五、P2 / P3：拓扑导航与探索

### 5.1 拓扑图导航（有目标）

1. 在环境中录一段覆盖主路径的视频/bag  
2. `create_topomap`：每隔约 1–1.5 s 存一张节点图  
3. 指定目标节点（或目标图像）  
4. 高层：在图上选子目标；底层：NoMaD 条件在「当前观测 + 子目标图」上输出航点  

成功标准：从起点走到终点，碰撞次数低、路径不乱绕。

### 5.2 无向探索（无目标）

- 使用 NoMaD 的 goal masking（`m=1`）  
- 配合 frontier / 拓扑扩展（论文框架）  
- **只有 NoMaD 权重支持探索**；GNM/ViNT 不能直接替代 explore 脚本  

---

## 六、目录与配置清单

### 6.1 必改/必看配置

| 文件 | 作用 |
|------|------|
| `deployment/config/models.yaml` | `nomad` 的 `config_path`、`ckpt_path` |
| `deployment/config/robot.yaml` | 最大线/角速度、控制话题（真机必改） |
| `train/config/` 下 nomad 相关 yaml | 确认 `context`、图像尺寸、扩散步数 |

### 6.2 数据盘放置建议

```bash
mkdir -p /root/gpufree-data/nomad/{bags,topomaps,runs,datasets}
# 大文件只放数据盘；代码与 conda 放系统盘，关机后环境还在
```

---

## 七、（可选）训练 / 微调

**默认建议：先用官方预训练，不要先训。**  
4090 + 50GB 内存足够微调，但公开数据下载与预处理很耗时间。

若要微调：

```bash
conda activate vint_train
cd /root/nomad/visualnav-transformer/train
python train.py -c config/<your_nomad_config>.yaml
```

数据需处理成：

```text
<traj>/
  0.jpg ... T.jpg
  traj_data.pkl   # position [T,2], yaw [T]
```

公开数据源（论文/仓库）：RECON、TartanDrive、SCAND、GoStanford2、SACSoN/HuRoN 等。  
`load_run` / `latest.pth` 可从官方 checkpoint 热启动。

---

## 八、风险与常见坑

| 问题 | 处理 |
|------|------|
| 扩散依赖装不上 | 按仓库说明单独 `pip install -e diffusion_policy/`，注意 PyTorch/CUDA 版本一致 |
| 推理输出乱飘 | 检查图像是否前视、resize/归一化是否与训练一致；确认 5 帧时序未乱序 |
| ROS Noetic 在云机难装 | P0/P1 **不要强上 ROS**；用 OpenCV 循环即可 |
| 关机后数据盘还在、镜像不含数据盘 | 重要权重可备份到系统盘或对象存储；大数据只放 `/root/gpufree-data` |
| 期望「语言指令导航」 | NoMaD 是**图像目标 / 探索**，不是 LLM-VLN；语言需另接目标生成模块 |
| 期望度量地图全局路径 | NoMaD 输出的是**相对航点 + 拓扑图**，不是经典 A* 栅格全局路径 |

---

## 九、验收标准（建议写进周汇报）

### 最低验收（P0+P1）

1. 云机 4090 上加载 NoMaD 预训练权重成功  
2. 对视频流/摄像头连续推理，画面上绘制 8 步预测路径  
3. 记录：分辨率、输入帧率、推理 Hz、单帧延迟  

### 进阶验收（P2）

4. 用自采走廊视频建成拓扑图，指定终点图，完成「子目标切换 + 局部航点」演示  

### 真机验收（P4，临港）

5. ROS 话题对齐，底盘跟随航点，室内短距离到达目标图位置  

---

## 十、建议执行清单（可打勾）

### Day 1（环境）

- [ ] 系统盘建 `/root/nomad`，克隆 `visualnav-transformer` + `diffusion_policy`  
- [ ] conda 环境创建成功，`torch.cuda.is_available()`  
- [ ] 下载 NoMaD `*.pth`，写入 `models.yaml`  
- [ ] 单次前向冒烟测试通过  

### Day 2（实时）

- [ ] 写/改「摄像头或 mp4 → 5 帧缓冲 → NoMaD → 画航点」脚本  
- [ ] 测 Hz 与延迟，保存一段 demo 视频到 `/root/gpufree-data/nomad/runs/`  
- [ ] （可选）对比 goal / no-goal 两种 mask 行为  

### Day 3+（拓扑 / 探索）

- [ ] 拓扑图构建与 `navigate` 流程  
- [ ] `explore` 无向模式  
- [ ] 整理配置与命令进本笔记「附录」  

---

## 十一、关键链接

| 资源 | 链接 |
|------|------|
| 论文 PDF | https://arxiv.org/pdf/2310.07896 |
| 项目页 | https://general-navigation-models.github.io/nomad/ |
| 代码 | https://github.com/robodhruv/visualnav-transformer |
| 预训练权重 | https://drive.google.com/drive/folders/1a9yWR2iooXFAqjQHetz263--4_2FFggg |
| diffusion_policy | https://github.com/real-stanford/diffusion_policy |
| 系列总览 | https://general-navigation-models.github.io |

---

## 十二、与个人研究路径的关系

- NoMaD 属于 **连续控制 + Diffusion Policy** 路线，和综述里的第 2–3 代导航方法衔接。  
- 你当前算力（4090）完全覆盖「预训练部署 + 实时相机 demo + 轻量微调」。  
- 若后续论文偏 **VLN / VLA（语言目标）**，NoMaD 更适合作为：**视觉局部策略基线 / 探索模块**，语言层另接；不要把 NoMaD 单独当成完整 VLN 系统。

---

*文档版本：v1.0 · 2026-07-21 · 针对算力自由 RTX 4090 / 14C / 50GB 云机*
*
