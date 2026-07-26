# VLN 综述（8.10 全文汇报定稿）

> **标题（工作名）**：面向 Foundation Model 时代的视觉-语言导航：LAW 框架下的进展、定位与个人研究切口  
> **用途**：**2026-08-10 周一晚** 组会全文汇报（20–30 min）；7.27 进度会可裁剪使用  
> **版本**：**v1.0 定稿** · 2026-07-26  
> **作者**：华东师范大学 · 软件工程（非全日制）· VLN 方向  
> **主文献坐标系**：Zhang et al., *Vision-and-Language Navigation Today and Tomorrow*, TMLR 2024（**LAW**）  
> **已读锚点**：Uni-NaVid（RSS 2025）、NoMaD（CoRL 2023）、FLM 导航综述（ACM CSUR 2026）  
> **配套**：`LAW阅读表.md` · `VLN综述汇报-8.10.md`（Marp PPT）· `技术路线/IP-Budget-….md` · `近月VLN文献-….md`

### 撰写日志

| 日期 | 内容 |
|------|------|
| 7.20–7.21 | 进度版：§1–§4、§6 骨架 |
| **7.26** | **定稿**：补强 §2；写实 §5 前沿；§7 锁定倾向 **IP-Budget**；对齐 8.10 PPT |

---

## 1. 引言

### 1.1 问题动机

视觉-语言导航（Vision-and-Language Navigation, **VLN**）要求智能体在三维视觉环境中，根据自然语言指令完成到达目标点的移动。它同时涉及多模态理解、空间推理与序贯决策，是具身智能（Embodied AI）中连接「听懂人话」与「走对路」的核心任务，也与家庭服务机器人、导览与陪护等应用密切相关。

从认知角度看，人类导航依赖地标导航（piloting）与路径积分（path integration），并形成认知地图；语言与空间认知深度耦合。因此 VLN 不仅是工程刷分问题，也是研究「语言如何绑定视觉与动作」的窗口。本文重点服务**方法梳理与开题站位**，认知部分仅作引入。

### 1.2 发展简史与评测传统

自 Anderson 等人提出 Room-to-Room（**R2R**, CVPR 2018）以来，VLN 形成了较完整的仿真评测传统：先在 Matterport3D **离散视点图**上 teleport（常称 VLN-DE），再逐步走向 Habitat 等**连续环境**（**VLN-CE**），并扩展出多语言（RxR）、对话（CVDN/TEACh）、目标指称（REVERIE）等变体。成功判定通常要求终点落入目标约 **3 m** 半径；常用指标包括成功率 **SR** 与路径效率加权的 **SPL**。

### 1.3 Foundation Model 带来的范式变化

近年来，以 BERT、CLIP、GPT 系列为代表的 **Foundation Models（FM）** 显著改变了 VLN 的技术路线：研究重心从手工注意力与 LSTM 策略，转向大规模预训练表征、指令/环境合成，以及直接以 LLM/VLM 作为推理或决策模块。需要强调的是：LLM 提升了语义推理与零样本可能，但 **并不自动替代** 几何建图、局部避障与低层控制（FLM 综述亦持此判断）；LAW 进一步指出，在 VLN 有界动作空间中，LLM 更适合作为**指令分解向导**，而非唯一决策者。

### 1.4 本文视角：为何采用 LAW

既有 VLN 综述（如 Gu et al. 2022 等）多采用自底向上罗列 benchmark 与方法创新的方式，对 LLM/VLM 时代的系统组织不足。LAW 综述（Zhang et al., TMLR 2024）采用 **top-down** 视角，将挑战与方法纳入 **World Model（世界模型）— Human Model（人类模型）— VLN Agent（导航智能体）** 框架，并明确讨论 FM 在数据与知识、表征、决策、任务学习中的角色。

本文即以 LAW 为领域地图，结合个人已读的 Uni-NaVid、NoMaD 与 FLM 综述，整理 VLN 的任务设定、技术演进、代表工作与开放问题，并在个人约束（在职、仿真为主、临港真机可选）下提出候选研究切口，供开题讨论。2025–2026 虽已有更新的 VLN/大模型导航综述，但本文仍以 LAW 为**结构底图**，新文献作前沿补丁，避免框架反复切换。

### 1.5 范围与读者

**本文范围**：以室内 instruction-following VLN / VLN-CE 为主；驾驶与无人机导航仅作对比提及；不展开纯视觉无语言导航。  
**主要读者**：导师组会与开题委员会——期望看到清晰坐标系、已读文献站位、以及可执行的仿真研究切口，而非穷尽式文献清单。

---

## 2. 任务与 Benchmark

### 2.1 任务定义

典型 VLN episode 可概括为：

1. 智能体在起点接收自然语言指令（单轮或多轮）；  
2. 以第一人称观测环境（全景或前视 RGB，可选深度）；  
3. 逐步输出动作，形成轨迹——在离散设定中为相邻视点跳转，在连续设定中为低层控制（如前进 0.25 m、转向固定角度）；  
4. 若终点落入目标点给定半径（常用 **3 m**）内，则判定成功；  
5. 扩展设定可允许中途对话、物体检测或操作（如 REVERIE、ALFRED）。

### 2.2 离散环境（VLN-DE）与连续环境（VLN-CE）

| 维度 | VLN-DE（如 R2R on Matterport3D） | VLN-CE（如 R2R-CE on Habitat） |
|------|----------------------------------|--------------------------------|
| 移动方式 | 预定义 connectivity graph 上 teleport | 连续空间中逐步运动 |
| 动作语义 | 选择下一视点 / 停止 | 前进、转向等低层控制 |
| 与机器人差距 | 较大（忽略碰撞与精确控制） | 更接近真实导航 |
| 常见桥接 | — | **Waypoint predictor**：先预测局部可导航点，再复用 DE 策略选点 |

对以毕业与发表为目标、且实验以仿真为主的研究者，**VLN-CE 是更合理的主战场**：评测更贴近机器人叙事，同时仍可在 Habitat 等平台复现。

### 2.3 R2R 与 VLN-CE：开题必懂的两点设定

**R2R（Anderson et al., CVPR 2018）** 奠定室内指令跟随范式：在 Matterport3D 扫描房屋的**离散视点图**上，智能体根据英语指令在图上跳转；成功通常要求最终视点落入目标约 3 m。其贡献不仅是数据集，更是把「语言→轨迹」变成可复现的监督学习/模仿学习评测协议。后续大量工作（Speaker-Follower、HAMT、DUET 等）均以 R2R 或其变体为试金石。

**VLN-CE（Krantz et al., ECCV 2020）** 指出：离散图 teleport **掩盖了碰撞、定位误差与低层控制**，与机器人导航差距过大。作者将 R2R 指令迁移到 Habitat **连续环境**，动作为前进/转向等，并提出用 **waypoint 预测** 桥接已有 DE 策略。对本文而言：**开题与第一篇实验默认对准 VLN-CE（如 R2R-CE）**；R2R/DE 数字仅作对照叙事，不以离散图 SOTA 为毕业主指标。

### 2.4 代表性数据集（按 LAW 四轴速记）

LAW 建议从 **World / Human / Agent / Data** 四轴理解 benchmark，而非死记名称：

| 数据集 | World | Human | Agent 要点 |
|--------|-------|-------|------------|
| **R2R** | 室内 Matterport3D | 单轮、细粒度动作向指令 | 离散图导航祖师 |
| **RxR** | 同上 | 多语言；更密时空对齐 | 规模与语言多样性↑；长指令更考验记忆 |
| **VLN-CE / Robo-VLN** | Habitat 连续 | 多继承 R2R 指令 | 连续动作 / 更真实控制 |
| **REVERIE / SOON** | 室内 | 偏目标向 | 到达后还需定位物体 |
| **CVDN / TEACh** | 室内 | 多轮对话 / 自由对话 | 交互式导航 |

需注意：R2R 等数据存在 **最短路径偏差**——真实人类导航常含绕路与停顿，最短路径分布并不完全代表现实。

### 2.5 评价指标

| 指标 | 含义 | 使用提示 |
|------|------|----------|
| **NE** | 终点到目标的平均最短路距离 | 越小越好 |
| **SR** | 是否进入成功半径 | 主成功指标 |
| **SPL** | 成功且按路径长度加权 | 惩罚绕路，**比 SR 更严** |
| **CLS** | 相对参考路径的覆盖与效率 | 指令忠实度 |
| **nDTW / sDTW** | 与真值轨迹的动态时间规整；sDTW 再结合成功 | 轨迹形态是否贴近示范 |

汇报与写论文时建议同时报告 **SR 与 SPL**，避免「能到但乱走」被单一 SR 掩盖。效率类工作（如本文倾向的记忆预算）还必须报告 **延迟 / token 数 / FPS** 中至少一项。

---

## 3. LAW 框架与四代技术路线

> **7.21 扩写重点**：把 LAW 三块讲成「可闭卷复述」的结构；每块只钉少量锚点论文，细节见 `LAW阅读表.md`。

### 3.1 LAW：World · Human · Agent

把 VLN 想成「跟着口头指示在陌生房子里找路」，三块分工是：

| 模型 | 像人的什么能力 | 核心问题 |
|------|----------------|----------|
| **World Model** | 眼睛 + 记忆 | 看见什么、走过哪、换房能否泛化 |
| **Human Model** | 听懂人话 | 指令歧义、词如何对上眼前物体 |
| **VLN Agent** | 动脑 + 迈步 | 接地、规划、输出动作 |

每一步循环：感知与记忆（World）→ 理解意图（Human）→ 决策执行（Agent）→ 世界状态更新。

Foundation Model 在其中大致扮演四类角色：

1. **数据与知识**：环境/指令增强、合成、注入常识；  
2. **表征**：通用视觉、文本、历史编码；  
3. **决策**：规划器、对话管理、通用决策 agent；  
4. **任务学习**：预训练任务、ICL、微调。

**记忆口诀**：LAW 管「问题切块」；四代路线管「方法长什么样」——汇报时先画 LAW，再叠代际。

### 3.2 World Model：记忆与泛化

#### （1）为什么必须有记忆？

与 VQA 不同，VLN 是序贯决策：当前动作依赖过去观测与动作。没有历史，智能体容易绕圈或重复探索。

#### （2）记忆形态怎么演进？

1. **LSTM 隐式记忆**（R2R 早期 Seq2Seq）——压缩、有损、难大规模并行预训练；  
2. **Recurrent state token**（如逐步更新的 [CLS]）——仍受逐步更新限制；  
3. **序列历史编码**（锚点 **HAMT**：全景空间编码 + 跨步时间编码）——利于大规模预训练；  
4. **图/地图记忆**（锚点 **DUET** 全局拓扑 + 局部动作；**BEVBert** 等鸟瞰/网格语义图）——显式空间结构，利长轨迹与全局规划；  
5. **语言化记忆**（NavGPT 式 caption 历史；MapGPT/MC-GPT 将拓扑写成可读地图）——服务 LLM agent，但 caption 会丢细节。

#### （3）场景泛化：environment bias

训练场景有限 → Val-Seen / Val-Unseen 差距显著。缓解路径：

- 更强视觉骨干：ResNet → **CLIP**（图文对齐）→ 视频 FM（时序）；  
- 环境编辑与未来视角合成：EnvEdit、Pathdreamer 等；  
- **域内预训练**（PREVALENT、ScaleVLN）：LAW 强调，增强数据应进入 pre-train，而非只 fine-tune LSTM。

**关键结论**：**VLN 域内预训练的多模态 Transformer 往往优于直接用 Oscar/LXMERT 等通用 VLM 初始化**——互联网图文分布 ≠「指令–轨迹–动作」分布。

### 3.3 Human Model：歧义与接地泛化

#### （1）歧义从哪来？

单轮导航尤甚：地标当前不可见、多门相似、「左边」相对坐标系不清。FM 之前几乎缺少系统消歧方案。

#### （2）两条消歧路线

| 路线 | 做法 | 锚点 |
|------|------|------|
| **A. 自己消化** | CLIP/VLM 看清可见可区分物体 → 改写子指令；或 LLM 常识 × affordance | **VLN-Trans**、SayCan、LANA+ |
| **B. 开口问** | When / What / Oracle（何时问、问什么、谁答） | **VLN-Copilot**、CVDN 线 |

实用策略：单轮 benchmark 以 A 为主；可对话设定 A+B；真机用户能回一句时 B 作救命绳。

#### （3）接地泛化

LAW 关键区分：**语言风格**跨环境相对好迁移；难的是把词对齐到**未见场景的具体视觉实例**。对策：

- 预训练文本/跨模态表征：PRESS、VLN-BERT、CLEAR 等；  
- **指令合成**：Speaker-Follower 扩数据，但早期质量差；**Marky** 将质量提升至接近人类，并与 **ScaleVLN** 飞轮结合。

未来（LAW §6）：从单句指令 / 受限求助 → **开放情境对话**（协商、澄清、提议）。

### 3.4 VLN Agent：接地、规划与 FM 骨干

#### （1）接地与推理

每步要回答：执行指令的哪一段？哪一方向对得上语言？FM 时代主流是 **专用预训练任务**（HOP、未来语义、Masked Path、实体对齐），显式规则相对减少。

#### （2）两类规划

- **图规划**（DUET、ETPNav）：全局 frontier + 局部动作；CE 常加 waypoint 分层；  
- **LLM 规划**（LLM-Planner、VL-Map、SayNav）：拆子目标或代码式步骤。

**LAW §6 定调（必记）**：VLN 动作空间有界 → LLM **适合粗粒度向导**；**不适合**作唯一规划器；最终决策依赖感知与运动控制（或 VLM/策略网络）。

#### （3）骨干怎么换代

```
Seq2Seq+LSTM
  → Multimodal Transformer（VLN-BERT / HAMT）
  → Graph/Map Agent（DUET / BEVBert / ETPNav）
  → LLM/VLM Agent（NavGPT / MapGPT / DiscussNav…）
  → Streaming Video-VLA（NaVid → Uni-NaVid → …）
```

后两代常**并行**：一条「视觉→文本→LLM 推理」；一条「端到端视觉–动作」。Caption 路线易丢细节且易幻觉；VLA 路线更贴视觉，但训练与工程成本更高。

### 3.5 四代路线（汇报用简化版）

结合 LAW 与个人阅读清单，对外可采用：

| 代际 | 特征 | 代表 | 个人关系 |
|------|------|------|----------|
| 第 1 代 | Seq2Seq + LSTM | R2R 基线、Speaker-Follower | 历史起点 |
| 第 2 代 | Transformer + 图/拓扑记忆 | HAMT、DUET、ETPNav | CE 对照基线 |
| 第 3 代 | Streaming / Video VLA | NaVid、**Uni-NaVid**、StreamVLN | **已读锚点** |
| 第 4 代 | MLLM 零样本 + 可选 RL/微调 | NavGPT、Open-Nav、EvoNav 等 | 可兼看 |

说明：第 3/4 代是汇报用工作分类；LAW 原文按 World/Human/Agent 横切——**LAW 管问题结构，代际管方法谱系**，二者配合使用。

### 3.6 本节闭卷自检（3 问）

1. World 的两大挑战是什么？（记忆/历史；跨环境泛化）  
2. Human 消歧的两条路？（感知改写；信息寻求）  
3. LLM 在 VLN 规划中的定位？（辅助拆解，非 sole planner）

---

## 4. 代表性工作评述（已读三篇）

### 4.1 Uni-NaVid：连续环境下的视频 VLA 统一导航

**定位**：RSS 2025；在连续环境中，以 RGB 视频 + 自然语言为输入，端到端统一 VLN、ObjectNav、EQA、Human Following 四类任务。

**关键设计**：统一 I/O 与离散动作空间（前进/左右转/停止）；**Online Visual Token Merging** 压缩历史以支持在线部署；多任务联合训练产生协同。相对 NavGPT 一类「caption→LLM」方案，它减少了视觉转写损失，更贴近 LAW §5.3 的 **VLM/视频 Agent** 路线，也呼应 §6 对「缺具身视觉」的批评。

**对本文启示**：若主战场选 VLN-CE，Uni-NaVid / NaVid 系是重要对照与潜在基线；但全量数据与全面 SOTA 不适合作为在职条件下的第一目标，更宜抽取其 **在线记忆压缩、CE 动作接口、多任务 I/O 统一** 等可迁移点做小切口创新。

### 4.2 NoMaD：Goal Masked Diffusion 统一探索与导航

**定位**：CoRL 2023；以扩散策略在 goal-conditioned 设定下统一探索与导航，语言指令并非主接口。

**与 LAW 主线的关系**：NoMaD **相关但不是经典 instruction-following VLN 主线**。其价值在于：（1）连续控制与策略学习视角；（2）「探索-到达」一体化思想；（3）对 world model / 未来分布建模的启发（可与 Pathdreamer 等对照）。开题若走「探索-导航统一」，需额外设计如何接入自然语言，避免任务设定漂移。

### 4.3 FLM 导航综述：更宽的全栈地图

**定位**：ACM Computing Surveys 2026；系统综述 LLM 在机器人导航感知—规划—控制—交互—协同中的角色，并按 Indoor / On-road / Off-road 组织。

**与 LAW 的分工**：

| | FLM 综述 | LAW 综述 |
|--|----------|----------|
| 宽度 | 全栈导航 + 三环境 | VLN 专域 |
| 组织 | Pipeline + 环境 | World / Human / Agent |
| 用途 | 看清 LLM 导航大图 | 写 VLN 方法细账 |

**必记一句（FLM）**：LLM 推动导航从低层感知驱动走向语义推理驱动，但 **并未替代 SLAM 与实时控制**。这与 LAW「LLM 辅助规划」定调一致。

### 4.4 三篇对照总表

| 维度 | Uni-NaVid | NoMaD | FLM 综述 |
|------|-----------|-------|----------|
| 任务 | 多导航任务统一 | 探索+目标导航 | 综述全栈 |
| 语言角色 | 强（指令/问题） | 弱（偏 goal image） | 强（LLM 各模块） |
| 环境 | 连续 CE | 连续/机器人向 | 室内外皆有 |
| LAW 落点 | Agent·VLM | 控制/探索支线 | 宽坐标系 |
| 个人可用点 | CE 基线、记忆效率 | 方向 C 思想 | 汇报开场与边界 |

---

## 5. 2025–2026 前沿趋势

本节在 LAW 底图上补「方法谱系」补丁：优先服务**记忆效率 / 流式部署 / 进度与纠错 / 零样本记忆**四条与开题相关的线索。细读程度以摘要与公开介绍为主（**非逐篇精读**）；完整近月列表见 `技术路线/近月VLN文献-202605至202607.md`（find-papers，2026-05～07）。

### 5.1 Streaming 与长程视觉记忆效率

承接 Uni-NaVid 的 Online Token Merging，近年工作继续回答「历史越来越长，如何既省算力又不掉分」：

- **StreamVLN** 一类工作强调快慢双流与 KV/上下文管理，把部署友好的 streaming 做成系统能力。  
- **Efficient-VLN** 等从训练预算与递归记忆入手，说明「效率」既可以是推理 token，也可以是 GPU-hours。  
- **DART-VLN**（2026）探索测试时记忆衰减与防环正则，表明压缩/遗忘策略不必只在训练期固定。  
- **GA-VLN** 等从几何/BEV 表征侧做效率，与「语言驱动预算」正交，可作对照基线族。

**开题启示**：效率题仍有空间，但不宜再复述「再做一个 Token Merging」；需要**新的调度信号**（见 §7 IP-Budget）。

### 5.2 进度感知、反思与纠错

- **AwareVLN**（2026-05）显式建模智能体对「任务进度 / 自我状态」的推理，用结构推理与进度相关监督改进闭环。其进度信号服务于 **CoT / 决策解释**。  
- **ReflectVLN**（2026-07）强调反思式推理训练，把失败与修正纳入学习回路。  
- **DecoVLN** 将观测—推理—纠错解耦，并用自适应历史帧选择缓解长程误差累积。

**开题启示**：进度与纠错是 2026 热词；个人切口应写清——**进度用于资源分配，而非再训一套完整反思大模型**。

### 5.3 零样本、空间记忆与 Agent 化

- **SpaceVLN**（2026-06）：在线空间认知记忆 + 任务引导空间推理，统一 VLN 与 ObjectNav 的零样本设定。  
- **AgenticNav**：把导航写成工具调用（选点、查深度等），偏系统/agent 框架。  
- **EvoNav / Open-Nav** 线：Future-CoT、开源 LLM 本地部署等，降低「必须私有大模型 API」门槛。  
- **VLN-AVP** 等把长短时记忆用到具体应用（如泊车），说明记忆模块正在产品化，但也提醒任务域差异。

### 5.4 世界—动作联合建模（了解即可）

**FutureNav**、Anticipate-Before-Acting、部分 UAV World-Action 工作把正向/逆向动力学与未来空间态写进训练目标。这类工作算力与故事体量偏大，**不适合作为在职条件下的第一篇默认主线**，但 Related Work 需一句话切割：「我们不做完整 world model 重训，只做可插拔预算模块」。

### 5.5 小结：前沿如何接到个人切口

| 前沿簇 | 代表 | 我可借的点 | 我不碰的点 |
|--------|------|------------|------------|
| 流式记忆效率 | Uni-NaVid、StreamVLN、DART | 冻结骨干 + 改压缩策略 | 全量重训 VLA |
| 进度/反思 | AwareVLN、ReflectVLN、DecoVLN | 进度信号的存在性 | 完整 CoT 大模型 |
| 空间/零样本记忆 | SpaceVLN、AgenticNav | 记忆层次叙事 | 从零搭 agent 框架 |
| 世界模型 | FutureNav 等 | Related 切割句 | 多目标 4B+ 训 SOTA |

---

## 6. 挑战与开放问题（据 LAW §6）

| 维度 | 现状问题 | 未来方向 |
|------|----------|----------|
| Benchmark | 最短路径偏差、静态、可扩展性不足 | 统一 sim-to-real 平台、动态环境、真日常任务 |
| World | 强 2D 表征不足以支撑 3D 空间语言 | 开放词汇 3D map / 3D FM |
| Human | 多为单轮指令或受限求助 | 情境化自由对话与协商 |
| Agent | 缺具身经验、幻觉、复杂规划不稳 | Embodied FM；**LLM 只辅助拆解** |
| Deployment | 感知差、具身差、真机数据稀缺 | 更好表征迁移、遥操作扩数据 |

对开题尤其重要的三条约束性结论：

1. **不要把「用 GPT 端到端导航」写成唯一贡献**——与领域共识和评测现实都不符；  
2. **抗幻觉**可做成方法模块：感知校验「计划中的物体是否可见」；  
3. **仿真主实验 + 真机可选补充**与 LAW 的 Deployment 讨论兼容，不必绑定大规模真机。

---

## 7. 个人研究条件与研究方向（倾向已明确）

### 7.1 约束与策略（已确认）

- 非全日制，苏州在职；临港实验室 **月均约 2 次**；  
- 主实验 **纯仿真**（Habitat + 云 GPU）；真机 **非毕业硬性**（默认 L0，稳定后可选 L1）；  
- 每周约 15–20 小时；目标约 18–20 个月内形成「**CCF-C + CCF-B** + 毕业论文」叙事；  
- 不宜完整复现 Uni-NaVid 级全量训练与全面 SOTA；  
- 相对组内 HyperDCM（持续学习记忆）：**第一篇不做同故事 CL**，换问题维。

### 7.2 候选谱系与当前倾向

| 方向 | 一句话 | LAW 位置 | 仿真友好 | 现状 |
|------|--------|----------|----------|------|
| **A★ IP-Budget** | 指令进度 → 自适应 short/long 视觉历史预算 | World + Agent·效率 | ⭐⭐⭐ | **个人主推** |
| B 零样本 MLLM | LLM 拆解 + 校验执行 | Agent | ⭐⭐ | 备选 |
| C 探索-导航 | NoMaD + 语言不确定度切换 | Agent 边缘 | ⭐⭐ | 备选 |
| D 对话消歧 | 改写 + 受控提问 | Human | ⭐⭐⭐ | 备选 |
| E 轻量化部署 | 系统演示 | Agent·工程 | ⭐⭐⭐ | 可并入 A 的工程章 |

### 7.3 主推切口：IP-Budget（一页纸）

**一句话问题**：Streaming VLA（如 Uni-NaVid）多用固定/相似度启发式压缩视觉历史，**很少用「指令走到哪一段」来分配 token 预算**；能否在冻结骨干上，用轻量进度信号动态调节 short/long 预算，使 **SR/SPL 不掉或略升，同时峰值 tokens/延迟明显下降**？

**最小方法核**：

1. **进度估计 A0**：指令分段 + 图文相似度 → \(p_t\in[0,1]\)（EMA 平滑）；Oracle 作消融上界。  
2. **预算策略 v0**：按进度区间给出 \(B_{\mathrm{short}}, B_{\mathrm{long}}, \tau\)。  
3. **EnforceBudget**：接入 Online Token Merging 之后做截断/额外合并。  

**切割**：

| 对照 | 差异 |
|------|------|
| Uni-NaVid Merging | 固定 τ；我们改 **budget 调度** |
| AwareVLN | 进度→推理；我们进度→**资源分配** |
| StreamVLN / 几何剪枝 | 依据结构；我们依据 **instruction progress** |
| HyperDCM | CL + 双曲记忆；我们 **不做 CL** |

**验证**：R2R-CE（可先子集）主表 SR/SPL + tokens/FPS；消融含 Fixed-Tight、Oracle、Shuffle。  
**投递**：稳健冲 **CCF-C**；会址优先 **PRCV（国内）/ ICIP 2027（新加坡）**；详案见 `技术路线/IP-Budget-指令进度感知自适应历史预算.md`。  
**节奏**：约 5–7 个月出可投稿稿（第一次写小论文，不激进赶 1–2 月）。

> **状态说明**：以上为 **个人已倾向、待导师开题确认** 的主线；若导师否决，按 §7.2 备选切换，不推倒综述框架。

---

## 8. 时间线与下一步

| 节点 | 交付 |
|------|------|
| **7.27（可能）** | 进度口头；可指向本文定稿与 PPT |
| **8.10 周一晚** | **本文 + Marp PPT** 全文汇报（20–30 min） |
| 8 月中后 | 按反馈改综述/开题初稿；P0 补读；Habitat 首次安装记录 |
| 8.24 | 开题准备进度（若双周会） |
| 9 月中旬前 | 开题；正式敲定是否锁定 IP-Budget |

**实验侧（开题后）**：P0 跑通 NaVid/Uni-NaVid 评测 + token 日志 → 实现进度器与 EnforceBudget → 主表与消融 → 英文短文冲 C。

---

## 9. 小结

VLN 要求智能体在视觉环境中跟随自然语言到达目标。Foundation Model 时代，LAW 框架提示分别建设世界记忆与泛化、人类意图理解与消歧、以及可落地的接地与规划智能体；LLM 应定位为辅助向导而非唯一控制器。已读工作中，FLM 提供宽地图，LAW 提供 VLN 深结构，Uni-NaVid 锚定连续环境视频 VLA 与在线记忆压缩，NoMaD 提醒连续控制与探索支线。2025–2026 前沿在 streaming 效率、进度/反思、空间零样本记忆与世界—动作建模上快速推进；个人在仿真 VLN-CE、在职与有限真机约束下，倾向以 **IP-Budget（指令进度感知的自适应历史预算）** 作为第一篇 CCF-C 小切口，并按 8.10 汇报征求导师确认后进入开题与环境搭建。

---

## 参考文献（定稿核心）

1. Anderson et al. Vision-and-Language Navigation. CVPR 2018. (R2R)  
2. Krantz et al. Beyond the Nav-Graph: VLN in Continuous Environments. ECCV 2020. (VLN-CE)  
3. Zhang et al. Vision-and-Language Navigation Today and Tomorrow. TMLR 2024. (LAW)  
4. Chen et al. History Aware Multimodal Transformer (HAMT). NeurIPS 2021.  
5. Chen et al. Dual-scale Graph Transformer (DUET). CVPR 2022.  
6. Zhou et al. NavGPT. AAAI 2024.  
7. Zhang et al. Uni-NaVid. RSS 2025.  
8. Shah et al. NoMaD. CoRL 2023.  
9. Pan et al. Robot Navigation via Foundation Language Models: A Review. ACM CSUR 2026. (FLM)  
10. Ku et al. Room-Across-Room (RxR). EMNLP 2020.  
11. Fried et al. Speaker-Follower. NeurIPS 2018.  
12. Wang et al. Scaling Data Generation in VLN (ScaleVLN). ICCV 2023.  
13. AwareVLN. arXiv:2605.22816, 2026.  
14. SpaceVLN. arXiv:2606.08992, 2026.  
15. FutureNav. arXiv:2606.30367, 2026.  
16. DART-VLN. arXiv:2607.01043, 2026.  
17. ReflectVLN. arXiv:2607.12680, 2026.  
18. Token-Wise Latent Streaming…. arXiv:2607.16806, 2026.  

（StreamVLN / DecoVLN / Efficient-VLN / EvoNav / Open-Nav 等见必看清单与近月文献表；开题 BibTeX 再统一格式。）

---

## 附录 A · 文档状态

| 项目 | 状态 |
|------|------|
| 版本 | **v1.0 定稿** · 2026-07-26（对齐 8.10） |
| 预估字数 | 正文约 **7000+** 汉字量级（含表） |
| LAW 阅读表 | `学习笔记/LAW阅读表.md` ✅ |
| PPT（8.10） | `VLN综述汇报-8.10.md`（Marp）· `VLN综述汇报-8.10.html`（浏览器投屏） |
| 旧 PPT 提纲 | `VLN综述汇报-PPT提纲.md`（进度版 15 页，可归档） |
| 技术路线 | `技术路线/IP-Budget-指令进度感知自适应历史预算.md` |

---

*本文档为学习与组会材料，不作为正式投稿稿。导师反馈后可再出 v1.1。*
