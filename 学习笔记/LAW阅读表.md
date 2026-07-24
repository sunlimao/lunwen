# LAW 阅读表 · VLN Survey (TMLR 2024)

> **对应论文**：Vision-and-Language Navigation Today and Tomorrow: A Survey in the Era of Foundation Models  
> **框架**：LAW = Language / Agent / World（文中称 World Model · Human Model · VLN Agent）  
> **整理时间**：2026-07-20  
> **用途**：7.27 周会进度材料；支撑 `VLN综述.md` §3  
> **配套**：`学习笔记/VLN综述.md`、`论文原文/Vision-and-Language Navigation Today and Tomorrow.pdf`

---

## 使用说明

- 每列至少 **5 篇**可引用代表工作（本表已超额）  
- 「可进 PPT」：✓ = 汇报优先提及；△ = 备用  
- 阅读状态：✅ 已在 LAW 精读中覆盖；📖 需回查原文细节时再翻

---

## 一、World Model（世界模型）

**核心问题**：如何表示环境、编码历史记忆、泛化到未见场景？

| # | 代表方法 | 年份 | 一句话贡献 | 子主题 | 可进PPT | 状态 |
|---|----------|------|------------|--------|---------|------|
| 1 | **HAMT** (Chen et al.) | 2021 | 全景编码 + 历史序列编码，支持大规模并行预训练 | 历史编码 | ✓ | ✅ |
| 2 | Recurrent VLN-BERT (Hong et al.) | 2021 | 用逐步更新的 [CLS] token 传递历史 | 历史编码 | △ | ✅ |
| 3 | Episodic Transformer (Pashevich et al.) | 2021 | 将轨迹各步单视图编成序列历史 | 历史编码 | △ | ✅ |
| 4 | **DUET** (Chen et al.) | 2022 | Think Global, Act Local：全局拓扑图 + 局部跨模态 | 图记忆/规划 | ✓ | ✅ |
| 5 | **BEVBert** (An et al.) | 2023 | 鸟瞰语义地图预训练，增强连续/度量空间理解 | 地图记忆 | ✓ | ✅ |
| 6 | GridMM (Wang et al.) | 2023 | 网格记忆地图建模观测历史 | 地图记忆 | △ | ✅ |
| 7 | CLIP for VLN (Shen et al.) | 2022 | 用 CLIP 视觉编码器替代 ResNet，图文对齐更强 | 视觉表征 | ✓ | ✅ |
| 8 | EnvEdit (Li et al.) | 2022 | 编辑 Matterport 场景外观/风格做环境增强 | 环境增强 | △ | ✅ |
| 9 | Pathdreamer (Koh et al.) | 2021 | 由当前观测预测未来视角，作 world model / 增广 | 未来预测 | △ | ✅ |
| 10 | ScaleVLN (Wang et al.) | 2023 | 大规模合成指令-轨迹 + 域内预训练飞轮 | 域内预训练 | ✓ | ✅ |
| 11 | PREVALENT (Hao et al.) | 2020 | VLN 域内多模态预训练，常作后续初始化 | 域内预训练 | ✓ | ✅ |
| 12 | MapGPT / MC-GPT | 2024 | 拓扑图语言化，作 LLM agent 的外部记忆 | 语言记忆 | ✓ | ✅ |

**World 模块金句**：域内 instruction-path 预训练往往优于直接用 Oscar/LXMERT 等通用 VLM 初始化；记忆从 LSTM → 序列历史 → 图/地图 → 语言地图演进。

---

## 二、Human Model（人类模型）

**核心问题**：如何消解歧义指令？如何把语言接地到未见视觉环境？

| # | 代表方法 | 年份 | 一句话贡献 | 子主题 | 可进PPT | 状态 |
|---|----------|------|------------|--------|---------|------|
| 1 | **VLN-Trans** (Zhang & Kordjamshidi) | 2023 | CLIP 找可见可区分物体，Translator 把糊指令译成易跟子指令 | 歧义·感知改写 | ✓ | ✅ |
| 2 | LANA / LANA+ (Wang et al.) | 2023 | 能执行也能生成路线描述；+ 版用 CLIP 检索显著地标 | 双向语言/地标 | ✓ | ✅ |
| 3 | KERM (Li et al.) | 2023 | 为导航视角检索语言事实知识，增强推理 | 知识增强 | △ | ✅ |
| 4 | NavHint (Zhang et al.) | 2024 | Hint 数据集提供细视觉描述，避免只盯指令物体 | 视觉补全 | △ | ✅ |
| 5 | SayCan (Ahn et al.) | 2022 | LLM 动作排序 × 场景 affordance，过滤不可执行项 | 常识×可执行 | ✓ | ✅ |
| 6 | **VLN-Copilot** (Qiao et al.) | 2024 | 困惑时主动求助，LLM 作辅航 copilot | 信息寻求 | ✓ | ✅ |
| 7 | Just Ask / CVDN 线 (Chi; Thomason 等) | 2020 | 交互式求助：何时问、问什么 | 信息寻求 | △ | ✅ |
| 8 | PRESS (Li et al.) | 2019 | 微调 BERT 提升未见指令措辞泛化 | 文本表征 | △ | ✅ |
| 9 | VLN-BERT / Airbert | 2020/21 | 网页图文对预训练，增强跨模态语言表征 | 跨模态表征 | △ | ✅ |
| 10 | **Speaker-Follower** (Fried et al.) | 2018 | 轨迹→伪指令增强；经典数据飞轮起点 | 指令合成 | ✓ | ✅ |
| 11 | **Marky** (Wang; Kamath et al.) | 2022/23 | 多模态 mT5 + 地标对齐，合成指令近人类质量 | 指令合成 | ✓ | ✅ |
| 12 | CLEAR (Li et al.) | 2022 | 跨语言表征对齐到共享视觉概念 | 跨语言接地 | △ | ✅ |

**Human 模块金句**：语言风格相对易跨环境泛化；难点是 **把词对齐到未见场景的具体视觉**。消歧两条路：自己改写（感知+常识）或开口问（When/What/Oracle）。

---

## 三、VLN Agent（导航智能体）

**核心问题**：如何接地与推理、如何规划、如何把 FM 当成决策骨干？

| # | 代表方法 | 年份 | 一句话贡献 | 子主题 | 可进PPT | 状态 |
|---|----------|------|------------|--------|---------|------|
| 1 | HOP / HOP+ (Qiao et al.) | 2022/23 | History-and-Order 感知预训练，强化轨迹顺序 | 接地预训练 | ✓ | ✅ |
| 2 | LOViS (Zhang & Kordjamshidi) | 2022 | 分任务练方向感与视觉信号 | 接地预训练 | △ | ✅ |
| 3 | Masked Path Modeling (Dou et al.) | 2023 | 遮挡子路径再重建，增强路径理解 | 接地预训练 | △ | ✅ |
| 4 | **DUET** (同上) | 2022 | 双尺度图 Transformer：全局 frontier + 局部动作 | 图规划 | ✓ | ✅ |
| 5 | ETPNav (An et al.) | 2024 | 连续环境中演化拓扑规划 | CE·图规划 | ✓ | ✅ |
| 6 | LLM-Planner / A2Nav / Mic | 2023 | LLM 拆子目标，动态结合检测物体调整计划 | LLM 规划 | ✓ | ✅ |
| 7 | VL-Map / SayNav | 2023/24 | 代码式/场景图式计划 + 可查询地图执行 | LLM 规划 | △ | ✅ |
| 8 | **NavGPT** (Zhou et al.) | 2024 | GPT-4 零样本：视觉描述+指令→显式推理与动作 | LLM Agent | ✓ | ✅ |
| 9 | **NavGPT-2** (Zhou et al.) | 2025 | 用 InstructBLIP 等 VLM 表征增强导航策略与推理 | VLM Agent | ✓ | ✅ |
| 10 | MapGPT / DiscussNav / InstructNav | 2024 | 语言地图 / 多专家讨论 / 子任务+价值图 | LLM Agent | ✓ | ✅ |
| 11 | NavCoT (Lin et al.) | 2024 | 微调 LLM：世界模型 + CoT 导航推理 | 微调 LLM | △ | ✅ |
| 12 | CLIP-NAV / Waypoint 桥接 CE | 2022+ | 零样本 CLIP 决策；waypoint 把 DE 方法迁到 CE | VLM / CE | ✓ | ✅ |
| 13 | **Uni-NaVid** (已读) | 2025 | 视频 VLA 统一四类导航；在线 token 合并 | Streaming VLA | ✓ | ✅ |

**Agent 模块金句（LAW §6 定调）**：在 VLN 中，LLM **不宜作唯一规划器**，更适合 **结构化拆解指令**；最终决策仍依赖感知与运动控制（或 VLM/策略网络）。

---

## 四、跨模块速查（汇报常用对照）

| 若导师问… | 指向本表 |
|-----------|----------|
| 历史怎么建？ | World：HAMT → DUET/BEVBert → MapGPT |
| 指令听不清怎么办？ | Human：VLN-Trans / VLN-Copilot |
| 数据不够？ | World：ScaleVLN；Human：Marky |
| LLM 能不能端到端导航？ | Agent：NavGPT 可零样本；但建议 LLM 辅助 + VLM/策略执行 |
| 和你读过的三篇关系？ | Uni-NaVid→Agent 表 #13；NoMaD→连续控制支线（非本表主线）；FLM→更宽全栈 |

---

## 五、与个人候选方向的映射（备开题）

| 候选方向 | 优先精读本表条目 |
|----------|------------------|
| A 长程记忆/效率 | HAMT、GridMM、BEVBert、Uni-NaVid |
| B 零样本 MLLM | NavGPT、NavGPT-2、DiscussNav、InstructNav |
| C 探索-导航统一 | Pathdreamer、NoMaD（表外）、ETPNav |
| D 对话消歧 | VLN-Trans、VLN-Copilot、CVDN 线 |
| E 轻量化部署 | CLIP-NAV、Waypoint-CE、Online Token Merging（Uni-NaVid） |

---

## 六、打卡

| 项目 | 状态 |
|------|------|
| World ≥5 篇 | ✅（12） |
| Human ≥5 篇 | ✅（12） |
| Agent ≥5 篇 | ✅（13） |
| 可供 7.27 直接展示 | ✅ |

---

*文档版本：v1.0 | 2026-07-20 | 对应双周备会周 W30*
