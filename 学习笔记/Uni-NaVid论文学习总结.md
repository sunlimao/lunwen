# Uni-NaVid 论文学习总结

> **用途**：文献综述撰写参考（VLN 方向）  
> **论文**：Uni-NaVid: A Video-based Vision-Language-Action Model for Unifying Embodied Navigation Tasks  
> **发表**：Robotics: Science and Systems (RSS) 2025  
> **arXiv**：[2412.06224](https://arxiv.org/abs/2412.06224)  
> **代码**：[GitHub - jzhzhang/Uni-NaVid](https://github.com/jzhzhang/Uni-NaVid)  
> **整理时间**：2026-07-11

---

## 一、文献基本信息

| 项目 | 内容 |
|------|------|
| 标题 | Uni-NaVid: A Video-based Vision-Language-Action Model for Unifying Embodied Navigation Tasks |
| 作者 | Jiazhao Zhang, Kunyu Wang, Shaoan Wang 等 |
| 单位 | 北京大学、Galbot、北京智源人工智能研究院 |
| 会议 | RSS 2025 |
| 任务定位 | 具身导航（Embodied Navigation）统一建模 |
| 核心范式 | Video-based Vision-Language-Action (VLA) |

### 引用格式（BibTeX）

```bibtex
@article{zhang2024uni,
  title={Uni-NaVid: A Video-based Vision-Language-Action Model for Unifying Embodied Navigation Tasks},
  author={Zhang, Jiazhao and Wang, Kunyu and Wang, Shaoan and Li, Minghan and Liu, Haoran and Wei, Songlin and Wang, Zhongyuan and Zhang, Zhizheng and Wang, He},
  journal={Robotics: Science and Systems},
  year={2025}
}
```

---

## 二、研究背景与动机

### 2.1 问题定义

具身导航（Embodied Navigation）要求智能体在三维环境中理解人类指令并自主移动。实际应用中的导航智能体需同时处理多种交互需求：

- 跟随自然语言路径指令（VLN）
- 搜索指定物体（ObjectNav）
- 走到相关区域后回答问题（EQA）
- 在动态环境中跟踪指定行人（Human Following）

### 2.2 现有方法的不足

| 方法类型 | 代表工作 | 主要局限 |
|----------|----------|----------|
| 任务专用模型 | 各任务独立训练 | 无法共享能力，难以部署为通用 agent |
| 伪统一模型 | NaviLLM、InstructNav | 依赖离散路点图/预建地图，连续环境灵活性差 |
| 零样本 LLM 方案 | NavGPT、InstructNav+GPT | 视觉转文本信息损失大，推理效率低 |
| 单任务 VLA | NaVid | 仅 VLN，难以泛化到其他导航任务 |
| 纯仿真 IL/RL | DD-PPO、PIRLNav | sim-to-real 差距大，泛化有限 |

### 2.3 Uni-NaVid 的定位

Uni-NaVid 是**首个**在**连续环境**下，以**仅 RGB 视频 + 自然语言**为输入、**端到端 VLA** 方式统一四类主流导航任务的模型。

与相关工作的关键对比：

| 方法 | 连续环境 | 多任务统一 | 仅 RGB | 端到端 |
|------|:--------:|:----------:|:------:|:------:|
| NaviLLM | ✗ | 部分 | ✗ | ✗ |
| InstructNav | ✗ | 部分 | ✓ | ✗ |
| Poliformer | ✓ | 部分 | ✗ | ✓ |
| NaVid | ✓ | ✗（仅 VLN） | ✓ | ✓ |
| **Uni-NaVid** | ✓ | ✓（4 任务） | ✓ | ✓ |

### 2.4 论文回答的三个核心问题

1. **如何统一建模？** — 将不同任务 I/O 统一为 token 序列，用 next-token prediction 联合学习
2. **如何高效部署？** — Online Visual Token Merging + 4 步 foresight prediction + 异步执行
3. **多任务是否协同？** — 联合训练优于单任务训练，存在显著 synergy

---

## 三、统一的任务定义

### 3.1 四类导航任务

| 任务 | 输入 | 输出 | 成功标准 |
|------|------|------|----------|
| **VLN** | 路径/地标描述 | 导航动作 | 距目标 ≤ 3m |
| **ObjectNav** | 目标物体描述 | 探索+停止 | 距物体 ≤ 1m |
| **EQA** | 关于环境的问题 | 先导航，再回答 | 答案正确 |
| **Human Following** | 行人外观描述 | 跟踪动作 | 距目标人 ≤ 2m 且面向对方 |

### 3.2 统一 I/O 格式

**输入**（所有导航任务）：

```
历史 RGB 视频 {x₁, ..., xₜ} + 自然语言指令/问题
```

**输出**（两种模式）：

```
导航模式：{Long}{Short}{Current} <NAV> {Instruction} → 4 个动作 token
问答模式：{视觉历史} {Question} → 自然语言答案
```

### 3.3 统一动作空间

| 动作 | 物理含义 |
|------|----------|
| FORWARD | 前进 25 cm |
| TURN-LEFT | 左转 30° |
| TURN-RIGHT | 右转 30° |
| STOP | 停止 |

---

## 四、方法架构

### 4.1 整体 Pipeline

```
RGB 视频流 + 自然语言指令
        ↓
EVA-CLIP 视觉编码器（每帧 256 patch tokens）
        ↓
跨模态投影器 P_V → observation tokens
        ↓
Online Visual Token Merging（压缩历史）
        ↓
Vicuna-7B LLM
        ↓
4 个动作 token / 文本答案
```

### 4.2 核心组件

| 组件 | 选型 | 是否训练 | 作用 |
|------|------|----------|------|
| 视觉编码器 | EVA-CLIP (`eva_vit_g.pth`) | 冻结 | 图像 → visual tokens |
| 跨模态投影器 | MLP projector | 训练 | 视觉特征对齐到语言空间 |
| 语言模型 | Vicuna-7B-v1.5 | 微调 | 统一推理与生成 |
| 记忆模块 | Online Token Merging | 推理时在线更新 | 压缩长视频历史 |

### 4.3 形式化定义

在时刻 \(T\)，给定：

- 自然语言指令 \(\mathcal{I}\)
- 第一视角 RGB 视频 \(\mathcal{O}_T = \{\mathbf{x}_1, \cdots, \mathbf{x}_T\}\)

输出未来 \(k=4\) 步动作：

\[
\{\mathcal{A}_T, \mathcal{A}_{T+1}, \mathcal{A}_{T+2}, \mathcal{A}_{T+3}\}
\]

---

## 五、核心创新一：Online Visual Token Merging

### 5.1 动机

每帧 256 tokens，\(T\) 帧共 \(T \times 256\) tokens，随导航步数线性增长，LLM 推理不可承受。导航场景的两个观察：

1. **越近的帧越重要**（避障、跟踪、转弯）
2. **相邻帧/相邻像素高度冗余**

### 5.2 设计灵感

借鉴 **Atkinson-Shiffrin 记忆模型**，分三层：

| 记忆类型 | 认知含义 | 时间范围 | 压缩比 α | 压缩后 tokens |
|----------|----------|----------|----------|---------------|
| **Current** | 当前感知 | 最新 1 帧 | 2 | 64 |
| **Short-term** | 短期连续 | 最近 B=64 帧 | 8 | 4/帧 |
| **Long-term** | 长期摘要 | 更早历史 | 16 | 1/段 |

### 5.3 Grid Pooling

将 patch tokens 视为空间网格，分块平均池化：

\[
\text{GridPool}(\mathbf{X}, \alpha): \quad 256 \rightarrow \frac{256}{\alpha^2}
\]

### 5.4 在线更新流程

每来一帧新图像：

1. 新帧 → GridPool → 64 个 Current tokens
2. 旧 Current → 压缩 → 推入 Short-term buffer
3. Short-term 最老帧 → 压缩为 1 token
4. 与 Long-term 最后一项算余弦相似度
   - \> τ=0.95 → 加权融合进已有 long-term token
   - ≤ τ → 插入新 long-term token

Long-term 融合公式：

\[
\mathbf{X}_{long} = \frac{1}{K+1}(K \cdot \mathbf{X}_{long} + \mathbf{X}_{short \rightarrow long})
\]

### 5.5 效果

- 平均推理约 **0.2 秒/次**，等效 **5 Hz**
- Token 总量从 \(T \times 256\) 压缩到约数百级别
- 增量更新，无需每步重算全部历史

### 5.6 消融结论（记忆结构）

| 配置 | VLN SR | EQA ACC |
|------|--------|---------|
| 仅 Current | 9.61% | 32.5% |
| Curr + Short | 39.7% | 44.1% |
| **Curr + Short + Long** | **48.7%** | **47.3%** |

**Long-term 对 VLN 至关重要**（去掉后 SR 下降约 80%）；Following 对 memory 依赖最小。

---

## 六、核心创新二：Token 组织与动作规划

### 6.1 输入 Token 序列

**导航任务**：

```
{Long_term_frames} {Short_term_frames} {Current_frame} <NAV> {Instruction}
```

**输出**：

```
<Action_0> <Action_1> <Action_2> <Action_3>
```

### 6.2 特殊 Token

| Token | 作用 |
|-------|------|
| Observation indicator | 标记后续为视觉 tokens |
| Frame separator | 区分不同帧/时间段的视觉信息 |
| `<NAV>` | 声明导航模式，输出动作而非文本 |

### 6.3 `<NAV>` 的必要性

EQA 任务输入也是问题文本，LLM 需区分「先走再答」还是「直接答」：

| 配置 | VLN SR | EQA ACC |
|------|--------|---------|
| 完整模型 | 48.7% | 47.3% |
| 无 `<NAV>` | 35.2% | **20.4%** |

### 6.4 Foresight Prediction（4 步预测）

一次预测未来 4 步动作（k=4 为实验最优），支持：

- **长程规划**：鼓励模型做短程计划
- **异步部署**：推理与执行并行，非阻塞导航

### 6.5 EQA 两阶段流程

```
阶段 1（导航）：{视觉tokens} <NAV> {问题} → 动作序列直到 STOP
阶段 2（问答）：{导航历史} {问题}（无 <NAV>）→ 文本答案
```

---

## 七、数据构建与训练

### 7.1 数据规模

| 类别 | 样本数 | 来源/说明 |
|------|--------|-----------|
| VLN | 2.4M | VLN-CE R2R/RxR（GT + DAgger + 低层指令） |
| ObjectNav | 483K | HM3D（L3MVN 专家探索轨迹，非最短路径） |
| EQA | 250K | MP3D-EQA（240K 动作 + 10K 问答） |
| Human Following | 544K | 自建 Habitat 3.0 多人场景 |
| **导航小计** | **3.6M** | 861 个仿真场景 |
| VQA 辅助 | 2.3M | LLaMA-VID、Panda-70M 等 |
| **总计** | **5.9M** | |

### 7.2 数据采集要点

- **VLN**：GT 轨迹（0.64M）+ DAgger 纠错轨迹（1.69M）
- **ObjectNav**：必须用专家探索轨迹；最短路径训练仅 30.1% SR，探索轨迹达 73.7% SR
- **采样**：1 FPS，减少帧间冗余
- **增强**：ChatGPT 指令改写（VLN +2.31% SR，ObjectNav +3.7% SR）

### 7.3 两阶段训练

```
Stage 1：Image QA 预训练投影器 → Video QA 微调投影器 + LLM
Stage 2：全部 5.9M 数据联合训练（1 epoch）
```

| 配置项 | 值 |
|--------|-----|
| 硬件 | 40 × NVIDIA H800，约 35 小时 |
| 总 GPU 时 | 1400 GPU·h |
| 精度 | bf16 + DeepSpeed ZeRO-2 |
| 学习率 | 1e-5 |
| 帧率 | 1 FPS |

### 7.4 VQA 辅助数据的作用

| 配置 | EQA ACC |
|------|---------|
| 有 VQA | **47.3%** |
| 无 VQA | **1.19%** |

VQA 数据对 EQA 能力和 sim-to-real 视觉泛化至关重要。

---

## 八、实验结果

### 8.1 主结果汇总

| 任务 | Benchmark | 指标 | Uni-NaVid | 主要对比 | 备注 |
|------|-----------|------|-----------|----------|------|
| VLN | R2R Val-Unseen | SR / SPL | **47.0% / 42.7%** | NaVid 37.4% / 35.9% | 仅 RGB |
| VLN | RxR Val-Unseen | SR / SPL | **48.7% / 40.9%** | NaVid 23.8% / 21.2% | 长指令提升大 |
| ObjectNav | HM3D | SR / SPL | **73.7% / 37.1%** | PIRLNav 70.4% / 34.1% | 无深度/里程计 |
| EQA | MP3D-EQA | ACC | **54.4%** | NaviLLM 47.4% | 连续环境 |
| Following | HM3D 自建 | SR / FR | **61.2% / 71.9%** | IBVS+GT 50.6% | 无需检测框 |
| VQA | ScanQA | CIDEr | **94.72** | BridgeQA 83.75 | 空间理解 |

### 8.2 评价指标说明

| 指标 | 含义 | 适用 |
|------|------|------|
| **SR** | Success Rate，最终成功到达目标的比例 | VLN、ObjectNav、Following |
| **OS** | Oracle Success Rate，中途曾靠近目标即算成功 | VLN |
| **SPL** | 成功率 × 路径效率惩罚，越短越好 | VLN、ObjectNav |
| **NE** | Navigation Error，最终离目标的距离 | VLN |
| **ACC** | 问答准确率 | EQA |
| **FR** | Following Rate，逐步跟对目标的比例 | Following |
| **CR** | Collision Rate，与行人碰撞比例 | Following |

### 8.3 与 NaVid 的对比（同路线 VLA）

| Benchmark | NaVid | Uni-NaVid | 提升 |
|-----------|-------|-----------|------|
| R2R SR | 37.4% | 47.0% | +9.6%（相对 +25.7%） |
| RxR SR | 23.8% | 48.7% | +24.9%（相对 +105%） |

说明多任务联合训练 + 更大数据 + 更强 memory 带来显著增益。

### 8.4 与 ETPNav 等的差距（需客观陈述）

ETPNav（全景+深度+路点）R2R SR 57.0%，高于 Uni-NaVid 47.0%。  
差距主要来自**输入模态更少**（仅 RGB），而非方法本身失败。

### 8.5 多任务协同（Figure 5）

- 联合训练 > 单任务训练，**所有任务均受益**
- VLN、ObjectNav、EQA 提升最明显；Following 提升较小
- 数据 3M → 6M 继续提升，但边际递减

### 8.6 关键消融实验

| 变体 | VLN SR | ObjNav SR | EQA ACC | Follow SR |
|------|--------|-----------|---------|-----------|
| 完整模型 | 48.7% | 73.7% | 47.3% | 61.2% |
| 无 `<NAV>` | 35.2% | 69.1% | 20.4% | 55.1% |
| 无 VQA 数据 | 40.5% | 50.6% | 1.19% | 58.8% |
| 仅 Current memory | 9.61% | 44.3% | 32.5% | 56.3% |

---

## 九、真机部署

### 9.1 硬件

| 组件 | 型号 |
|------|------|
| 机器人 | Unitree GO2 |
| 相机 | RealSense D455（640×480，90° HFOV，仅 RGB） |
| 推理 | 远程 NVIDIA A100 |
| 通信 | 便携式 Wi-Fi |

### 9.2 系统架构

云端推理 + 端侧执行：机器人上传 RGB 帧与指令，服务器返回 4 个动作，GO2 本地控制器执行。

### 9.3 真机 VLN 结果（50 条指令，零样本）

| 方法 | 简单指令 SR | 复杂指令 SR |
|------|-------------|-------------|
| NaVid | 80% | 20% |
| **Uni-NaVid** | **92%** | **84%** |

复杂多步指令上优势极大，是 sim-to-real 的重要证据。

### 9.4 非阻塞导航

- 一次推理 4 步，执行中并行处理新帧
- 新动作到达则覆盖旧计划
- 总延迟：推理 ~0.2s + 通信 ~0.3s ≈ 0.5s/步

---

## 十、与相关工作的关系（文献综述可用）

### 10.1 技术谱系

```
Seq2Seq VLN (2018)
    → Graph/Topological (DUET, ETPNav)
        → Streaming VLA (NaVid, RSS 2024)
            → Uni-NaVid (RSS 2025, 多任务统一)
                → StreamVLN, VLN-R1, Open-Nav ...
```

### 10.2 与 NaVid 的关系

| 维度 | NaVid | Uni-NaVid |
|------|-------|-----------|
| 任务 | 仅 VLN | VLN + ObjectNav + EQA + Following |
| 架构 | EVA-CLIP + Vicuna-7B | 同族 |
| Memory | 有 Token Merging | 三层在线合并（更强） |
| 数据 | VLN only | 3.6M 多任务 + 2.3M VQA |
| 真机 | 有 | 有，复杂指令显著更好 |

Uni-NaVid 可视为 NaVid 的**多任务扩展与工程增强**。

### 10.3 与 NoMaD 的对比（可写入综述对比段）

| 维度 | NoMaD | Uni-NaVid |
|------|-------|-----------|
| 输入条件 | 可选 goal image（视觉目标） | 自然语言指令 |
| 动作建模 | Diffusion Policy（连续、多模态） | 离散 token（4 类动作） |
| 探索-导航 | Goal masking 统一 | `<NAV>` + 多任务 token 统一 |
| 语言 | 弱 | 强（核心输入） |
| 真机 | 有 | 有 |

**综述可写**：NoMaD 解决了探索与导航的策略统一；Uni-NaVid 进一步解决**语言条件下多导航任务的 VLA 统一**，二者在「统一策略」思路上可对照讨论。

### 10.4 在 LAW 框架中的位置

参考 [VLN Survey (2407.07035)](https://arxiv.org/pdf/2407.07035) 的 LAW 框架：

| 维度 | Uni-NaVid 贡献 |
|------|----------------|
| **World Model** | Online Token Merging 作为高效视觉历史编码 |
| **Human Model** | 自然语言统一四类任务；`<NAV>` 任务路由 |
| **VLN Agent** | 端到端 Video-VLA；4 步 foresight；异步部署 |

Foundation Model 角色：**Agent policy backbone**（Vicuna-7B 作为统一策略网络）。

---

## 十一、优势与局限（综述讨论节可用）

### 11.1 优势

1. **统一建模有效**：四任务联合训练存在协同增益，非简单拼凑
2. **仅 RGB 输入**：易部署，无需深度/全景/里程计
3. **Online Token Merging**：解决长视频 VLA 的效率瓶颈（~5Hz）
4. **数据工程扎实**：3.6M 导航 + DAgger + 指令增强 + VQA 共训
5. **sim-to-real 验证**：真机零样本，复杂指令 84% SR
6. **实验全面**：多 benchmark + 消融 + 真机

### 11.2 局限

1. **动作空间离散且粗**：4 类动作（25cm/30°），精细避障有限
2. **依赖远程 GPU**：真机部署需 A100 服务器，非 onboard
3. **仿真数据为主**：3.6M 数据均在仿真采集，真机实验规模小（50 条）
4. **未超越多传感器 SOTA**：R2R 上低于 ETPNav 等（57% vs 47%）
5. **开源不完整**：完整训练数据未公开，ObjectNav 因 license 略降
6. **Following 碰撞率**：CR 2.07%，高于保守策略 IBVS（0.80%）

### 11.3 未来方向（论文 Conclusion + 可延伸）

- 融合更多基础具身技能（navigation + manipulation）
- 端侧轻量化推理
- 连续动作空间（可借鉴 NoMaD 的 Diffusion Policy）
- 更大规模真机验证与 sim-to-real 域适应

---

## 十二、文献综述可直接使用的表述

### 12.1 一句话概括

> Uni-NaVid 提出首个在连续环境下以仅 RGB 视频和自然语言为输入、端到端统一 VLN、ObjectNav、EQA 与 Human Following 四类导航任务的视频 VLA 模型，通过 Online Visual Token Merging 实现约 5Hz 推理，并在仿真 benchmark 与真机零样本实验中验证多任务联合学习的协同增益。

### 12.2 方法段（约 150 字）

> Zhang 等人提出的 Uni-NaVid 采用 EVA-CLIP 与 Vicuna-7B 构成 Video-VLA 架构，将四类导航任务的输入输出统一为 token 序列，以 next-token prediction 联合训练。针对长程导航中视觉 token 线性增长的问题，作者借鉴 Atkinson-Shiffrin 记忆模型提出 Online Visual Token Merging，将历史帧分为 Current、Short-term 与 Long-term 三层并在线压缩，在保持长程记忆的同时将推理速度提升至约 5Hz。模型一次预测未来 4 步动作，支持异步非阻塞部署。

### 12.3 实验段（约 100 字）

> 在 VLN-CE R2R/RxR、HM3D ObjectNav、MP3D-EQA 及自建 Human Following benchmark 上，Uni-NaVid 在仅使用 RGB 输入的设定下达到 SOTA 或接近 SOTA 性能，其中 RxR SR 达 48.7%，较单任务 VLA 前作 NaVid 提升约一倍。消融实验表明长期视觉记忆对 VLN 至关重要，VQA 辅助训练对 EQA 几乎不可或缺。真机实验在 50 条复杂指令上达到 84% 成功率，验证了仿真到真实的零样本迁移能力。

### 12.4 评价段（约 80 字）

> Uni-NaVid 在统一多任务导航与部署效率方面具有明显进展，但动作空间仍为离散高层指令，且真机实验规模有限；在 VLN-CE R2R 上仍低于使用全景视觉与深度信息的 ETPNav 等方法，反映仅 RGB 设定下的信息瓶颈。后续工作可在连续动作建模、端侧推理与大规模真机验证方向延伸。

---

## 十三、关键术语表

| 术语 | 英文 | 含义 |
|------|------|------|
| VLN | Vision-and-Language Navigation | 视觉语言导航 |
| VLN-CE | VLN in Continuous Environments | 连续环境 VLN |
| VLA | Vision-Language-Action | 视觉-语言-动作统一模型 |
| ObjectNav | Object Goal Navigation | 物体目标导航 |
| EQA | Embodied Question Answering | 具身问答 |
| SOTA | State of the Art | 当前最优 |
| SPL | Success weighted by Path Length | 路径加权成功率 |
| SR | Success Rate | 成功率 |
| OS | Oracle Success Rate | 中途曾成功即算 |
| DAgger | Dataset Aggregation | 迭代式专家纠错数据采集 |
| sim-to-real | Simulation to Real | 仿真到真实迁移 |
| Foresight Prediction | — | 一次预测多步未来动作 |
| Token Merging | — | 视觉 token 压缩合并 |
| LAW | Language-Agent-World | VLN 综述三维框架 |

---

## 十四、综述撰写建议（三周内）

### 第 1 周：定位与框架

- [ ] 用 LAW 框架确定 Uni-NaVid 在「World / Human / Agent」中的位置
- [ ] 写「具身导航 + 基础模型」背景 1 段
- [ ] 写「从离散到连续、从单任务到多任务」发展脉络 1 段

### 第 2 周：方法与对比

- [ ] 用本文第四节～第七节写 Uni-NaVid 方法综述（约 800 字）
- [ ] 对比 NaVid、ETPNav、NaviLLM、NoMaD 各写 1 小段
- [ ] 整理 Table：方法 × 环境 × 输入 × 任务 × 代表 SR

### 第 3 周：讨论与展望

- [ ] 写优势/局限/未来方向（用第十一节）
- [ ] 衔接你的研究方向：「轻量化 VLN-CE / 记忆效率 / 部署友好」
- [ ] 通读润色，统一引用格式

---

## 附录：核心数据速查

| 项目 | 数值 |
|------|------|
| 导航训练数据 | 3.6M |
| 总训练数据 | 5.9M |
| 仿真场景数 | 861 |
| 训练 GPU | 40 × H800，35h |
| 推理速度 | ~0.2s/次，~5Hz |
| 预测步数 k | 4 |
| Short buffer B | 64 |
| 融合阈值 τ | 0.95 |
| R2R SR / SPL | 47.0% / 42.7% |
| RxR SR / SPL | 48.7% / 40.9% |
| ObjectNav SR / SPL | 73.7% / 37.1% |
| EQA ACC | 54.4% |
| Following SR / FR | 61.2% / 71.9% |
| 真机复杂指令 SR | 84% |

---

*文档版本：v1.0 | 用途：文献综述 | 最后更新：2026-07-11*
