# P0 Uni-NaVid 环境搭建记录

> **开始日期**：2026-08-01  
> **Run ID**：R001–R003  
> **状态**：基础环境、权重与官方离线样例完成；等待 MP3D 场景数据运行 VLN-CE episode

## 1. 云实例

| 项目 | 实测值 |
|------|--------|
| GPU | NVIDIA L40 |
| 可见显存 | 46068 MiB |
| NVIDIA Driver | 580.126.09 |
| 镜像CUDA Toolkit | 11.8 / nvcc 11.8.89 |
| 容器系统 | Ubuntu 22.04开发镜像 |
| 系统盘 | `/`，30GB |
| 免费数据盘 | `/root/gpufree-data`，约49GB可用 |
| 镜像Conda | `/opt/conda` |
| Git | 2.34.1 |

## 2. 路径约定

所有可增长内容固定到：

```text
/root/gpufree-data/uninavid-workspace
├── repos
├── envs
├── conda-pkgs
├── cache
├── data
├── model_zoo
├── logs
└── scripts
```

环境变量由远端文件 `/root/gpufree-data/uninavid-workspace/env.sh` 统一设置。

本地可复现锁文件：

- `locks/requirements-lock-20260801.txt`：完整pip环境。
- `locks/conda-explicit-20260801.txt`：Conda精确包URL清单。
- `locks/environment-summary-20260801.txt`：GPU、驱动、CUDA与仓库commit摘要。

## 3. 操作日志

### 2026-08-01：基础检查

- SSH临时公钥连接通过。
- L40、CUDA、数据盘均正常。
- GitHub `git ls-remote` 访问正常。
- 非交互SSH不会自动读取 `.bashrc`，后续命令显式 `source env.sh`。

### 2026-08-01：官方环境复现

- 工作区：`/root/gpufree-data/uninavid-workspace`。
- Python环境：`envs/vlnce`，Python 3.8.20。
- Uni-NaVid：commit `79ef5ea3fea14c205342d1ab070563d84c7a966a`。
- NaVid-VLN-CE：commit `ce2f804a43fb23f1d52431ec24be1acf74c3f4f4`。
- Habitat-Lab v0.1.7：commit `d6ed1c0a0e786f16f261de2beafe347f4186d0d8`。
- Habitat-Sim：`0.1.7` headless官方构建。
- PyTorch：`2.0.1+cu117`；镜像CUDA Toolkit为11.8，L40调用正常。
- TorchVision：`0.15.2`；FlashAttention：`2.5.9.post1`。
- 官方推荐目录联接完成：NaVid仓库中的 `uninavid` 与 `model_zoo` 使用符号链接。

### 兼容性锁定

官方依赖含宽松下限，在2026年直接解析会选到不兼容的新包，复现时必须额外固定：

| 包 | 固定版本 | 原因 |
|----|----------|------|
| `tokenizers` | 0.13.3 | 新版不再支持Python 3.8，且与Transformers 4.31.0不匹配 |
| `opencv-python` | 4.8.1.78 | OpenCV 5改变返回形状，导致Habitat 0.1.7导入失败 |
| `lmdb` | 1.4.1 | 2.1.1的Python 3.8扩展存在符号错误 |
| `gym` | 0.17.3 | NaVid官方固定版本 |
| `numpy` | 1.23.5 | NaVid官方固定版本 |

容器额外安装系统运行库：`libopengl0`、`libgl1`、`libegl1`。

### 验证结果

```text
GPU: NVIDIA L40
PyTorch: 2.0.1+cu117
torch.cuda.is_available(): True
FlashAttention: 2.5.9.post1
FlashAttention CUDA tensor test: PASS, output=(1, 8, 2, 32), fp16
Habitat + Habitat-Sim + Habitat-Baselines import: PASS
Uni-NaVid + NaVid import: PASS
System disk used: 142MB / 30GB
Data disk used: 14GB / 49GB (36GB free)
```

### 待执行

- [x] 初始化数据盘目录和缓存变量。
- [x] 克隆并记录三个官方仓库commit。
- [x] 创建Python 3.8环境。
- [x] 安装Habitat-Sim/Lab 0.1.7。
- [x] 安装NaVid-VLN-CE与Uni-NaVid。
- [x] 完成核心导入与FlashAttention GPU烟雾测试。
- [x] 核算并下载Uni-NaVid权重与EVA视觉塔权重。
- [x] 运行官方 `vln_1` 和 `tracking_1` 离线样例并记录峰值显存。
- [ ] 准备MP3D/R2R-CE数据并运行单episode闭环。

## 4. 已知风险

- Habitat-Sim/Lab 0.1.7年代较早，Python依赖可能与新镜像冲突。
- 免费50GB数据盘只适合代码、环境与最小样例；完整MP3D和权重准备前需重新核算并扩容。
- 系统盘不可扩容，禁止把Conda包缓存、Hugging Face缓存和实验数据放在系统盘。
