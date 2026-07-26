# VLN 必看论文清单 · 阅读规划

> **用途**：追踪 VLN 前沿、开题综述、实验基线选型  
> **适用对象**：华东师范大学 · VLN 方向 · 非全日制研二  
> **研究阶段**：大方向 **VLN / VLN-CE**；细分方向待定（开题前探索）  
> **所在地**：苏州工业园同程旅行（在职）；每月约 **2 次** 周末赴 **临港实验室**  
> **近期优先**：**VLN 综述汇报**（导师 2026.7 要求）  
> **制定时间**：2026-07-12  
> **配套文档**：`VLN研究方向实施路径.md`、`Uni-NaVid论文学习总结.md`、`FLM导航综述学习笔记.md`

---

## 〇、方向未定时的阅读原则

> **现状**：主方向 VLN；细分切口待定；**7 月先完成综述汇报**。  
> **策略**：先广后窄——P0/P1 必读与方向无关；P2 定方向后再精读 3–5 篇。

### 近期第一优先：综述汇报（7 月）

| 必读 | 用途 |
|------|------|
| 已读：Uni-NaVid、NoMaD、FLM 综述 + 对应笔记 | 综述主体素材 |
| **P0-01 VLN Survey (LAW)** | 领域地图，汇报必备 |
| P0-02 R2R + P0-03 VLN-CE | 任务定义段（可只读 Abstract+实验节） |
| P2 前沿扫一眼（摘要即可） | StreamVLN、DecoVLN、EvoNav — 汇报「2026 趋势」一页 |

**并行事项**：8 月可能有**公安合作·视觉识别**项目（不确定）；**本清单仍以 VLN 为主线**，公安相关论文暂不纳入。

### 苏州 + 临港 · 阅读节奏

| 场景 | 适合做什么 |
|------|------------|
| **苏州周二/四晚** | 精读 P0/P1、写综述、做笔记 |
| **苏州周末（非临港周）** | 云 GPU 轻量复现、综述 PPT |
| **临港周末（月均 2 次）** | 实验室对接为主；少排需沉浸读长文的新论文 |
| **返程周日晚上** | 整理本周笔记，不新开大论文 |

**宿舍（9 月申请，临港附近）**：改善每次到场后的住宿与连续工作时间；**不改变每月 2 次频率**。

### 候选细分方向（供开题讨论）

> **2026-07-26**：个人倾向锁定 **A 的细化版 — IP-Budget（指令进度感知自适应历史预算）**，详案见 `VLN研究方向实施路径.md` §5。

| 方向 | 代表论文 | 真机依赖 | 优势 | 风险 | 与你背景 fit |
|------|----------|----------|------|------|-------------|
| **A★. IP-Budget（已倾向）** | Uni-NaVid, StreamVLN, AwareVLN, DecoVLN | **低** | 切割清晰；冻结骨干；效率+SR 双报表 | 竞品多，须靠 progress→budget 故事 | ⭐⭐⭐ |
| B. 零样本 MLLM | NavGPT, Open-Nav, EvoNav | **低** | 训练量小，苏州晚间可推进 | 创新难突出 | ⭐⭐ |
| C. 探索-导航统一 | NoMaD + VLN-CE | 中 | 结合已读 NoMaD | 创新点需非常清晰 | ⭐⭐ |
| D. 对话消歧 | CVDN, DialFRED | **低** | 华师大线相关 | 与 VLN-CE 主线稍远 | ⭐⭐ |
| E. 轻量化部署 | DILLM-VLN, AgentVLN | 中（短测加分） | 系统论文好写；临港可演示 | 需完整 pipeline | ⭐⭐⭐ |

**实验策略（已确认）**：主实验**纯仿真**；真机**非毕业硬性**，临港月均 2 次可作补充短测。

**定方向的三问**（和导师开会时用）：
1. 组里有没有 VLN-CE / Habitat / Uni-NaVid 现成环境？
2. 8 月公安项目是否启动？VLN 最低保留多少精力？
3. **是否同意锁定 IP-Budget（实施路径 §5）？** 还是改走 B/C？

## 一、CCF 分级说明（读表用）

| 标记 | 含义 | 常见 venue |
|------|------|------------|
| **CCF-A** | 顶级 | CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR, AAAI, ACL |
| **CCF-B** | 优秀 | ICRA, IROS, RSS, IEEE TMM, RA-L |
| **CCF-C** | 重要 | WACV, ICIP |
| **Top†** | 领域顶会但未入 CCF 表 | CoRL, TMLR |
| **Preprint** | 预印本，待正式发表 | arXiv |

> CCF 分级参考中国计算机学会推荐目录（2022版）。CoRL、TMLR 在具身智能/机器人领域影响力高，但未列入 CCF 计算机体系分类。

---

## 二、你已读论文（3 篇）

| # | 论文 | 会议/期刊 | CCF | 年份 | 代际 | 状态 |
|---|------|-----------|-----|------|------|------|
| ✅1 | **Uni-NaVid** — Video-based VLA 统一四类导航任务 | **RSS** | B | 2025 | 第3代 Streaming VLA | 已读+笔记 |
| ✅2 | **NoMaD** — Goal Masked Diffusion 统一探索与导航 | **CoRL** | Top† | 2023 | 扩散策略（非 LLM） | 已读 |
| ✅3 | **FLM 导航综述** — LLM 全栈导航 taxonomy | **ACM CSUR** | A | 2026 | 综述 | 已读+笔记 |

> 实施路径中还列了 **VLN Survey (LAW)**，若尚未精读，请优先补读（见 P0-01）。

---

## 三、VLN 四代技术路线（读论文前先建立坐标）

```
第1代  Seq2Seq + LSTM          R2R 开山时代（2018–2020）
         ↓
第2代  Graph/Topological       DUET, ETPNav, HAMT（2021–2023）
         ↓
第3代  Streaming VLA           NaVid → Uni-NaVid → StreamVLN（2024–2026）
         ↓
第4代  MLLM 零样本 + RL 微调   NavGPT, Open-Nav, VLN-R1, EvoNav（2024–2026）
```

**你的主战场**：第 3 代（VLN-CE + VLA），兼看第 4 代（零样本/RL 后训练）和第 2 代（Graph SOTA 对照）。

---

## 四、必读论文总表（按优先级）

### 图例

| 列 | 说明 |
|----|------|
| 优先级 | P0 立刻读 / P1 阶段0完成 / P2 写论文前 / P3 扩展视野 |
| 必读度 | ⭐⭐⭐ 核心 / ⭐⭐ 重要 / ⭐ 了解 |

---

### 🟥 P0 · 立刻读（开题 + 建图，2026.7–8）

| # | 论文 | 会议/期刊 | CCF | 年份 | 必读度 | 一句话介绍 | 与你研究的关系 |
|---|------|-----------|-----|------|--------|-----------|--------------|
| P0-01 | **Vision-and-Language Navigation: A Survey from Language Agent World Model Perspective** (LAW) | **TMLR** | Top† | 2024 | ⭐⭐⭐ | VLN 专域综述，LAW 三维框架（World/Human/Agent），四代路线梳理 | **领域地图**，开题必读 |
| P0-02 | **Vision-and-Language Navigation: Interpreting Visually-Grounded Navigation Instructions** (R2R) | **CVPR** | A | 2018 | ⭐⭐⭐ | VLN 开山之作：Matterport3D + 21K 指令 + 离散 viewpoint 导航 | 理解任务起源与 SR/SPL |
| P0-03 | **Beyond the Nav-Graph: VLN in Continuous Environments** (VLN-CE) | **ECCV** | A | 2020 | ⭐⭐⭐ | 把 R2R 轨迹映射到连续空间，引入碰撞与 velocity control | **你的主 benchmark** |
| P0-04 | **NaVid: Video-based VLM Plans the Next Step for VLN** | **RSS** | B | 2024 | ⭐⭐⭐ | 首个仅 RGB 视频 VLM 做 VLN-CE SOTA，Uni-NaVid 直接前作 | 理解 VLA 路线起点 |
| P0-05 | **Room-Across-Room: Multilingual VLN with Dense Spatiotemporal Grounding** (RxR) | **NeurIPS** | A | 2020 | ⭐⭐⭐ | 126K 多语言长指令，路径更绕更长，比 R2R 难很多 | Uni-NaVid 第二 benchmark |

**P0 阅读顺序**：P0-01 综述 → P0-02 R2R → P0-03 VLN-CE → P0-04 NaVid → P0-05 RxR  
**预计时间**：3–4 周（每周 15–20h）

---

### 🟧 P1 · 阶段0完成前（2026.8–9，基线+竞品）

| # | 论文 | 会议/期刊 | CCF | 年份 | 必读度 | 一句话介绍 | 与你研究的关系 |
|---|------|-----------|-----|------|--------|-----------|--------------|
| P1-01 | **ETPNav: Evolving Topological Planning for VLN in Continuous Environments** | **CVPR** | A | 2023 | ⭐⭐⭐ | 全景+深度+路点预测，R2R-CE SR≈57%，Graph 类 SOTA | **主要对比基线**（多传感器上限） |
| P1-02 | **Think Global, Act Local: Dual-scale Graph Transformer for VLN** (DUET) | **CVPR** | A | 2022 | ⭐⭐ | 全局-局部双尺度 graph transformer，R2R 离散 SOTA 代表 | 理解第2代 Graph 范式 |
| P1-03 | **History Aware Multimodal Transformer for VLN** (HAMT) | **NeurIPS** | A | 2021 | ⭐⭐⭐ | 显式编码历史观测，VLN 长程记忆里程碑 | **记忆模块设计灵感** |
| P1-04 | **NavGPT: Explicit Reasoning in VLN with LLMs** | **AAAI** | A | 2024 | ⭐⭐⭐ | 视觉→文字→GPT-4 CoT 逐步推理，零样本 VLN R2R SR≈34% | 零样本路线代表 / Related Work |
| P1-05 | **Open-Nav: Zero-Shot VLN-CE with Open-Source LLMs** | **ICRA** | B | 2025 | ⭐⭐ | 开源 LLM 本地部署做零样本 VLN-CE，spatial-temporal CoT | 方向 C 参考 / 部署思路 |
| P1-06 | **Towards Learning a Generalist Model for Embodied Navigation** (NaviLLM) | **CVPR** | A | 2024 | ⭐⭐ | Schema-based instruction 统一多任务 LLM 导航 | 多任务统一的前期探索 |

**P1 阅读顺序**：P1-03 HAMT → P1-02 DUET → P1-01 ETPNav → P1-04 NavGPT → P1-05 Open-Nav → P1-06 NaviLLM  
**预计时间**：4–5 周

---

### 🟨 P2 · 写第一篇 CCF C 前（2026.10–2027.2，前沿+创新对标）

| # | 论文 | 会议/期刊 | CCF | 年份 | 必读度 | 一句话介绍 | 与你研究的关系 |
|---|------|-----------|-----|------|--------|-----------|--------------|
| P2-01 | **StreamVLN: Streaming VLN via SlowFast Context Modeling** | **ICRA** | B | **2026** | ⭐⭐⭐ | 快慢双流：滑动窗口 KV cache + 3D token pruning，VLN-CE RGB SOTA | **记忆压缩直接竞品** |
| P2-02 | **Efficient-VLN: A Training-Efficient VLN Model** | Preprint | — | 2025 | ⭐⭐⭐ | Progressive + Recursive Memory，R2R-CE SR 64.2%，仅 282 GPU hours | **训练效率/记忆** 强相关 |
| P2-03 | **DecoVLN: Decoupling Observation, Reasoning, and Correction** | **CVPR** | A | **2026** | ⭐⭐⭐ | 自适应历史帧选择 + 状态-动作级纠错微调，长程闭环控制 | 记忆优化+误差累积，高度相关 |
| P2-04 | **DualVLN: Dual-System VLN Foundation Model** | **ICLR** | A | **2026** | ⭐⭐ | System2 VLM 推理 + System1 局部执行，VLN-CE/PE SOTA | 双系统架构新范式 |
| P2-05 | **VLN-R1: VLN via Reinforcement Fine-Tuning** | Preprint | — | 2025 | ⭐⭐ | SFT + GRPO 强化微调 + Time-Decayed Reward，VLN-CE 连续动作 | 第4代 RL 后训练路线 |
| P2-06 | **AgentVLN: Towards Agentic VLN** | Preprint | — | **2026** | ⭐⭐ | 3B 参数 VLM-as-Brain + 技能库 + 自校正，边缘部署导向 | 轻量化 agent 架构 |
| P2-07 | **EvoNav: Evolving Agent with Experience and Thought for Zero-shot VLN-CE** | **CVPR** | A | **2026** | ⭐⭐ | Future-CoT + History-CoE 进化式零样本 VLN-CE | 零样本+记忆，RQ4 相关 |
| P2-08 | **AwareVLN: Reasoning with Self-awareness for VLN** | **CVPR** | A | **2026** | ⭐⭐ | 结构化自感知推理 + 自动数据引擎，端到端 VLM 导航 | 自感知/进度跟踪 |
| P2-09 | **FantasyVLN: Unified Multimodal CoT Reasoning for VLN** | **CVPR** | A | **2026** | ⭐ | VAR 隐式 CoT，推理感知但不增加 token 开销 | CoT 效率优化 |
| P2-10 | **StereoNav: What Limits VLN?** | Preprint | — | **2026** | ⭐⭐ | 立体视觉 + 目标位置先验，R2R-CE SR 81.1%（3B RGB） | 感知增强上限参考 |

**P2 重点**：若做「记忆效率优化」，精读 **P2-01 StreamVLN、P2-02 Efficient-VLN、P2-03 DecoVLN** 三篇。

---

### 🟩 P3 · 扩展视野（经典基础 + 相邻方向，按需读）

#### A. 经典奠基（理解 VLN 演化，写综述 Related Work 用）

| # | 论文 | 会议/期刊 | CCF | 年份 | 一句话介绍 |
|---|------|-----------|-----|------|-----------|
| P3-A01 | **REVERIE: Remote Embodied Visual Referring Expression in Real Indoor Environments** | **ECCV** | A | 2020 | 导航+远程物体指代，「走到客厅找那个台灯」 |
| P3-A02 | **Vision-and-Language Navigation with Dialog (CVDN)** | **CVPR** | A | 2019 | 对话式 VLN，可问路人，Human Model 代表 |
| P3-A03 | **ALFRED: A Benchmark for Interactive Grounding** | **CVPR** | A | 2020 | 语言指令→家务操作序列（导航+交互） |
| P3-A04 | **DialFRED: Dialogue-Enabled Agents for Embodied Instruction Following** | **CVPR** | A | 2022 | ALFRED + 主动提问消歧 |
| P3-A05 | **Improving Vision-and-Language Navigation with Image-Text Pairs from the Web** (PREVALENT) | **CVPR** | A | 2021 | 网络图文预训练 VLN，早期 VLM 预训练 |
| P3-A06 | **Touchdown: Natural Language Navigation and Spatial Reasoning in Visual Street View** | **ACL** | A | 2019 | 户外街景 VLN（On-road 代表） |
| P3-A07 | **Fast and Slow Learning (FSL) / Early Seq2Seq VLN** | **CVPR/NeurIPS** | A | 2018–2019 | 早期 LSTM/Attention VLN 基线 |

#### B. 相邻技术（探索-导航、扩散策略、具身 VLA）

| # | 论文 | 会议/期刊 | CCF | 年份 | 一句话介绍 |
|---|------|-----------|-----|------|-----------|
| P3-B01 | **NoMaD** *(已读)* | **CoRL** | Top† | 2023 | Goal Masked Diffusion 统一目标导航与探索 |
| P3-B02 | **LM-Nav: Robotic Navigation with Large Pretrained Models** | **ICRA** | B | 2023 | CLIP 地标 + GPT-3 户外零样本导航 |
| P3-B03 | **VLN-PE: A Benchmark for Policy Execution in VLN** | Preprint | — | 2025 | VLN 策略执行新 benchmark |
| P3-B04 | **SayNav: 3D Scene Graph Mapping and Exploration for Object Navigation** | Preprint | — | 2024 | 3D scene graph + GPT 动态规划，AI2-THOR SR≈84% |
| P3-B05 | **PixNav: Zero-Shot Object Navigation with Pixel Goal** | **ICRA** | B | 2024 | 像素目标 + LLM 高层规划，HM3D ObjectNav |

#### C. 2026 前沿补充（持续追踪）

| # | 论文 | 会议/期刊 | CCF | 年份 | 一句话介绍 |
|---|------|-----------|-----|------|-----------|
| P3-C01 | **ProFocus: Proactive Perception and Focused Reasoning in VLN** | **CVPR** | A | 2026 | 训练 free：编排+感知+决策三 agent |
| P3-C02 | **InternVLA-N1 / DualVLN 前作** | Preprint | — | 2025 | 上海 AI Lab VLA 导航基础模型 |
| P3-C03 | **MossVLN** | **IEEE TMM** | B | 2024 | 轻量化 VLN，TMM 发表 |

---

## 五、2026 年前沿论文专题（重点标注）

> 截至 2026-07，以下论文代表 VLN 最新方向，建议 P2 阶段精读。

| 论文 | 会议 | CCF | 年份 | 核心贡献 | 关键数字 | 与你方向相关度 |
|------|------|-----|------|----------|----------|--------------|
| **StreamVLN** | ICRA 2026 | B | 2026 | 快慢双流 memory + KV cache 复用 | R2R-CE SR 56.9% / SPL 51.9% | ⭐⭐⭐ 记忆竞品 |
| **DecoVLN** | CVPR 2026 | A | 2026 | 观测-推理-纠错解耦，自适应 memory 帧选择 | 真机部署 | ⭐⭐⭐ 记忆+纠错 |
| **DualVLN** | ICLR 2026 | A | 2026 | 双系统：VLM 推理 + 局部执行器 | VLN-CE SOTA | ⭐⭐ 架构参考 |
| **EvoNav** | CVPR 2026 | A | 2026 | 零样本 VLN-CE，Future-CoT + History-CoE | 仿真+真机 | ⭐⭐ 零样本记忆 |
| **AwareVLN** | CVPR 2026 | A | 2026 | 自感知结构化推理，自动数据引擎 | Habitat SOTA | ⭐⭐ 进度感知 |
| **FantasyVLN** | CVPR 2026 | A | 2026 | 隐式 multimodal CoT，降 latency 一个数量级 | LH-VLN | ⭐ CoT 效率 |
| **AgentVLN** | arXiv 2026 | Preprint | 2026 | 3B VLM-as-Brain + 技能库，边缘部署 | RxR-CE SR 69.5% | ⭐⭐ 轻量 agent |
| **Efficient-VLN** | arXiv 2025 | Preprint | 2025 | 训练高效 memory，282 GPU hours | R2R-CE SR 64.2% | ⭐⭐⭐ 效率竞品 |
| **StereoNav** | arXiv 2026 | Preprint | 2026 | 立体 RGB + 目标先验 | R2R-CE SR 81.1% | ⭐⭐ 感知上限 |
| **VLN-R1** | arXiv 2025 | Preprint | 2025 | GRPO 强化微调 VLN-CE | VLN-CE strong | ⭐⭐ RL 后训练 |

---

## 六、经典论文专题（不可跳过）

> 写综述 Related Work「发展脉络」时必须引用。

| 论文 | 会议 | CCF | 年份 | 历史地位 | 为什么仍要读 |
|------|------|-----|------|----------|------------|
| **R2R** | CVPR 2018 | A | 2018 | VLN 任务定义 | 所有 benchmark 的源头 |
| **VLN-CE** | ECCV 2020 | A | 2020 | 离散→连续转折 | 你的实验环境 |
| **RxR** | NeurIPS 2020 | A | 2020 | 多语言长路径 | 长程记忆评测 |
| **HAMT** | NeurIPS 2021 | A | 2021 | 历史编码范式 | 记忆模块鼻祖 |
| **DUET** | CVPR 2022 | A | 2022 | Graph VLN 巅峰 | 理解第2代上限 |
| **ETPNav** | CVPR 2023 | A | 2023 | VLN-CE Graph SOTA | 对比基线 |
| **NaVid** | RSS 2024 | B | 2024 | 首个 Video-VLA VLN | Uni-NaVid 前传 |
| **NavGPT** | AAAI 2024 | A | 2024 | 首个 LLM 零样本 VLN | 第4代起点 |

---

## 七、按 LAW 框架分类（写综述用）

### World Model（环境/记忆/感知）

| 论文 | 会议 | CCF | 年份 | 贡献点 |
|------|------|-----|------|--------|
| VLN-CE | ECCV 2020 | A | 2020 | 连续环境定义 |
| HAMT | NeurIPS 2021 | A | 2021 | 历史 multimodal 编码 |
| ETPNav | CVPR 2023 | A | 2023 | 拓扑地图 evolving |
| NaVid / Uni-NaVid | RSS 2024/25 | B | 2024/25 | Video token 记忆 |
| StreamVLN | ICRA 2026 | B | 2026 | SlowFast memory |
| Efficient-VLN | arXiv 2025 | — | 2025 | Progressive/recursive memory |
| DecoVLN | CVPR 2026 | A | 2026 | 自适应帧选择 memory |
| NoMaD *(已读)* | CoRL 2023 | Top† | 2023 | 探索-导航统一 |

### Human Model（指令/交互/歧义）

| 论文 | 会议 | CCF | 年份 | 贡献点 |
|------|------|-----|------|--------|
| RxR | NeurIPS 2020 | A | 2020 | 多语言长自然指令 |
| CVDN | CVPR 2019 | A | 2019 | 对话式导航 |
| DialFRED | CVPR 2022 | A | 2022 | 主动提问消歧 |
| NavGPT | AAAI 2024 | A | 2024 | LLM CoT 指令推理 |
| Open-Nav | ICRA 2025 | B | 2025 | 开源 LLM 零样本 |

### Agent（策略/动作/执行）

| 论文 | 会议 | CCF | 年份 | 贡献点 |
|------|------|-----|------|--------|
| R2R | CVPR 2018 | A | 2018 | Seq2Seq 动作预测 |
| DUET | CVPR 2022 | A | 2022 | Graph 动作选择 |
| NaVid | RSS 2024 | B | 2024 | VLA 动作 token |
| Uni-NaVid *(已读)* | RSS 2025 | B | 2025 | 多任务 VLA |
| VLN-R1 | arXiv 2025 | — | 2025 | RL 微调动作 |
| DualVLN | ICLR 2026 | A | 2026 | 双系统执行 |
| AgentVLN | arXiv 2026 | — | 2026 | Agentic 技能库 |

---

## 八、分阶段阅读计划（对接实施路径）

### 阶段 0 · 打地基（2026.7 – 2026.9）

| 周 | 任务 | 论文 | 产出 |
|----|------|------|------|
| **W1** | **🔴 综述汇报** | P0-01 LAW + 已读三篇笔记 | 综述文档 + PPT 初稿 |
| W2 | 任务定义 | P0-02 R2R + P0-03 VLN-CE | 综述「任务与 benchmark」章节 |
| W3 | 前作+长指令 | P0-04 NaVid + P0-05 RxR | 综述「技术路线」章节 |
| W4 | 跑通代码 | — | Uni-NaVid 离线推理（苏州周末） |
| W5–6 | Graph 基线 | P1-01 ETPNav + P1-03 HAMT | 综述 Related Work 扩充 |
| W7 | 零样本+前沿 | P1-04 NavGPT；P2 摘要浏览 | 综述「前沿与候选方向」 |
| W8 | 开题准备 | — | 向导师汇报综述；收集反馈 |

> **8 月若公安项目启动**：W5–W8 可延后 2–4 周，W1–W3 综述成果保留为 VLN 主线资产。

### 阶段 1 · 第一篇 CCF C（2026.10 – 2027.2）

| 任务 | 论文 | 目的 |
|------|------|------|
| 竞品分析 | P2-01 StreamVLN, P2-02 Efficient-VLN, P2-03 DecoVLN | 记忆模块差异化 |
| 零样本参照 | P1-05 Open-Nav, P2-07 EvoNav | 避免撞车 |
| 实验对比 | P1-01 ETPNav（引用数字即可） | 说明与多传感器 SOTA 差距 |

### 阶段 2 · 第二篇 CCF B（2027.3 – 2027.10）

| 任务 | 论文 | 目的 |
|------|------|------|
| 架构扩展 | P2-04 DualVLN, P2-06 AgentVLN | 双系统/agent 范式 |
| 探索融合 | NoMaD *(已读)* + P2-05 VLN-R1 | 探索-导航切换 |
| 持续追踪 | 2026 新出论文 | 投稿前补 Related Work |

---

## 九、阅读打卡表

| # | 论文 | 优先级 | 会议 | CCF | 年份 | 状态 | 笔记 |
|---|------|--------|------|-----|------|------|------|
| — | Uni-NaVid | — | RSS | B | 2025 | ✅ 已读 | `Uni-NaVid论文学习总结.md` |
| — | NoMaD | — | CoRL | Top† | 2023 | ✅ 已读 | — |
| — | FLM 导航综述 | — | ACM CSUR | A | 2026 | ✅ 已读 | `FLM导航综述学习笔记.md` |
| P0-01 | VLN Survey (LAW) | P0 | TMLR | Top† | 2024 | ☐ | |
| P0-02 | R2R | P0 | CVPR | A | 2018 | ☐ | |
| P0-03 | VLN-CE | P0 | ECCV | A | 2020 | ☐ | |
| P0-04 | NaVid | P0 | RSS | B | 2024 | ☐ | |
| P0-05 | RxR | P0 | NeurIPS | A | 2020 | ☐ | |
| P1-01 | ETPNav | P1 | CVPR | A | 2023 | ☐ | |
| P1-02 | DUET | P1 | CVPR | A | 2022 | ☐ | |
| P1-03 | HAMT | P1 | NeurIPS | A | 2021 | ☐ | |
| P1-04 | NavGPT | P1 | AAAI | A | 2024 | ☐ | |
| P1-05 | Open-Nav | P1 | ICRA | B | 2025 | ☐ | |
| P1-06 | NaviLLM | P1 | CVPR | A | 2024 | ☐ | |
| P2-01 | StreamVLN | P2 | ICRA | B | 2026 | ☐ | |
| P2-02 | Efficient-VLN | P2 | arXiv | — | 2025 | ☐ | |
| P2-03 | DecoVLN | P2 | CVPR | A | 2026 | ☐ | |
| P2-04 | DualVLN | P2 | ICLR | A | 2026 | ☐ | |
| P2-05 | VLN-R1 | P2 | arXiv | — | 2025 | ☐ | |
| P2-06 | AgentVLN | P2 | arXiv | — | 2026 | ☐ | |
| P2-07 | EvoNav | P2 | CVPR | A | 2026 | ☐ | |
| P2-08 | AwareVLN | P2 | CVPR | A | 2026 | ☐ | |

---

## 十、单篇论文阅读模板

每读完一篇，在 `学习笔记/` 下建简要笔记，包含：

```markdown
# [论文简称] 阅读笔记

## 基本信息
- 会议/期刊：XXX | CCF-X | 年份
- arXiv：xxx
- 代码：xxx
- 技术代际：第 X 代（Seq2Seq / Graph / VLA / MLLM零样本）
- LAW 归类：World / Human / Agent

## 一句话
> ...

## 核心方法（3 点）
1. ...
2. ...
3. ...

## 实验
- Benchmark：
- 主指标（SR / SPL / …）：
- 关键数字：
- 主要对比方法：

## 与我的研究的关系
> 参照对象按论文类型自选：baseline、已读代表作、任务定义、或直接竞品。
> 例：经典论文对照 R2R/VLN-CE；Graph 论文对照 ETPNav；VLA 论文对照 NaVid/Uni-NaVid；零样本论文对照 NavGPT/Open-Nav。

- 任务 / benchmark 层面：（解决什么问题？用的什么数据集？）
- 方法层面：（技术路线异同？输入/输出/记忆/控制有何不同？）
- 实验层面：（指标多少？假设和 setting 是否与我一致？）
- 可借鉴：（哪些模块/思路能用到我的方案里？）
- 需避开 / 差异化：（哪些点已被做满？我不应重复什么？）

## 读后待查 / 待复现
- [ ] 需要精读 Section X
- [ ] 需要查代码模块 Y
- [ ] 需要补读引用 Z
```

**参照对象速查**（写「与我的研究的关系」时选用）：

| 论文类型 | 建议参照 |
|----------|----------|
| 任务 / Benchmark | R2R、VLN-CE、RxR |
| Graph / 拓扑规划 | ETPNav、DUET、HAMT |
| Streaming VLA | NaVid、Uni-NaVid、StreamVLN |
| 零样本 MLLM | NavGPT、Open-Nav、EvoNav |
| 记忆 / 效率 | HAMT、StreamVLN、Efficient-VLN、DecoVLN |
| 探索-导航 | NoMaD |
| 交互 / 消歧 | CVDN、DialFRED |

---

## 十一、链接速查

| 资源 | 链接 |
|------|------|
| VLN Survey (LAW) | https://arxiv.org/abs/2407.07035 |
| VLN Survey 代码/论文列表 | https://github.com/zhangyuejoslin/VLN-Survey-with-Foundation-Models |
| Uni-NaVid 代码 | https://github.com/jzhzhang/Uni-NaVid |
| NaVid-VLN-CE 评测 | https://github.com/jzhzhang/NaVid-VLN-CE |
| Open-Nav 代码 | https://github.com/YanyuanQiao/Open-Nav |
| StreamVLN 代码 | https://github.com/InternRobotics/StreamVLN |
| Papers With Code VLN | https://paperswithcode.com/task/vision-and-language-navigation |

---

## 十二、一句话总结

```
7月综述汇报 → P0/P1 建全景 → 开题定细分方向 → P2 精读3–5篇
                                    ↓
              仿真主实验(云4090) → 第一篇 CCF C → 毕业论文
    （临港月均2次：对接实验室+可选真机短测；主实验不依赖真机）
```

**核心原则**：
- **VLN 为主线**；7 月综述优先；8 月公安项目视情况插入
- 方向未定：P0+P1 必读；P2 浏览；定方向后再精读
- 每月 2 次临港，非每周；宿舍改善住宿不增加次数

---

*文档版本：v1.3 | 最后更新：2026-07-12*
