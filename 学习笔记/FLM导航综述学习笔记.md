# FLM 导航综述 · 详细学习笔记

> **用途**：文献综述撰写、开题报告、VLN 研究方向参考  
> **论文**：Robot Navigation via Foundation Language Models: A Review  
> **发表**：ACM Computing Surveys, Vol. 58, No. 11, Article 291 (April 2026)  
> **DOI**：[10.1145/3802539](https://doi.org/10.1145/3802539)  
> **作者单位**：华东师范大学、信息工程大学、上海理工大学、哈工大等  
> **整理时间**：2026-07-12  
> **配套文档**：`FLM导航综述分阶段学习计划.md`

---

## 一、文献基本信息

| 项目 | 内容 |
|------|------|
| 标题 | Robot Navigation via Foundation Language Models: A Review |
| 类型 | ACM Computing Surveys 系统性综述 |
| 页数 | 38 pages |
| 纳入文献 | 70 篇（39 方法 + 31 数据集/评测） |
| 核心贡献 | 全栈 taxonomy + 三环境分类 + 数据集/指标系统对比 |
| 与 VLN Survey (LAW) 关系 | 更宽（全栈 + 三环境）；VLN Survey 更专精 VLN 领域 |

### 引用格式（BibTeX）

```bibtex
@article{pan2026robot,
  title={Robot Navigation via Foundation Language Models: A Review},
  author={Pan, Haotian and Huang, Shibo and Yang, Jian and Mi, Jinpeng and others},
  journal={ACM Computing Surveys},
  volume={58},
  number={11},
  pages={Article 291},
  year={2026},
  doi={10.1145/3802539}
}
```

### 一句话概括

> 本文系统综述 LLM 在机器人导航全 pipeline（感知、规划、控制、交互、协同）中的角色，按 Indoor / On-road / Off-road 三环境分类，对比 70 篇代表文献的方法、数据集与评测指标，并围绕四个研究问题（RQ1–RQ4）总结挑战与未来方向。

---

## 二、全文结构（Figure 1）

```
Section 1   Introduction          背景、动机、本文贡献
Section 2   Background            LLM 基础 + 传统机器人导航
Section 3   Methodology           文献检索、纳入标准、RQ1–RQ4
Section 4   LLMs in Robot Navigation  ★ 核心
  ├─ 4.1 Perception               三种 Converter + 语义理解
  ├─ 4.2 Planning                 子任务分解 + 记忆 + 三种规划范式
  ├─ 4.3 Control                  四条低层控制路线（Table 3）
  ├─ 4.4 Interaction              人机交互（LIM2N 等）
  ├─ 4.5 Coordination             多机协同（集中式/分布式）
  └─ 4.6 Summary                  三环境差异总结（Table 4）
Section 5   Dataset and Simulators  数据集分类与对比（Table 5）
Section 6   Evaluation Metrics      指标定义 + 性能对比（Table 6）
Section 7   Challenges              五大挑战与局限
Section 8   Conclusions             RQ1–RQ4 答案 + 未来方向
```

### 核心 Taxonomy（Figure 2）

```
LLM in Robot Navigation
├── Perception（感知）
│   ├── Converter（三种转换器）
│   └── Semantics Understanding（语义理解）
├── Planning（规划）
│   ├── Memory（记忆）
│   ├── Task Planning（任务规划）
│   └── Dynamic Tuning（动态调整）
├── Control（控制）
├── Interaction（交互）
│   ├── Personalized Preferences
│   └── Communication
└── Coordination（协同）
    ├── Centralized（集中式）
    └── Decentralized（分布式）

三种环境：Indoor / On-road / Off-road
```

---

## 三、§1 Introduction — 背景与贡献

### 3.1 导航技术演进

| 阶段 | 特点 | 局限 |
|------|------|------|
| 早期模型方法 | EKF、地标识别、几何映射 | 依赖已知环境 |
| DL/RL 方法 | 从经验学习、模式识别 | 数据密集、不可解释、难调试 |
| **LLM 方法** | 语义推理、零样本泛化、人机交互 | 尚未替代 SLAM 与实时控制 |

**必记一句**：

> LLM 推动导航从「低层感知驱动」→「语义推理驱动」，但**未替代** SLAM 与实时控制。

### 3.2 代表工作（Introduction 点名）

| 工作 | 解决什么 |
|------|----------|
| **SayCan** | LLM 高层规划 + 技能价值函数验证物理可行性 |
| **VoxPoser** | LLM 生成 3D 价值场/约束 → 轨迹优化 |
| **Code-as-Policies** | 自然语言 → 可执行代码 → 机器人 SDK |
| **LIM2N** | 语言 + 手绘草图的多模态交互导航 |

### 3.3 本文 vs 已有 Survey 的四个差异

1. **全栈视角**：覆盖 perception → planning → control → interaction → coordination，而非仅 VLN 或任务规划
2. **环境导向分类**：按 Indoor / On-road / Off-road 三环境，而非仅按算法结构
3. **认知与具身桥接**：强调 LLM 的语义推理、记忆整合、指令-环境对齐
4. **数据集与指标系统对比**：跨环境量化比较，而非孤立 benchmark 报告

---

## 四、§2 Background — 技术基础

### 4.1 LLM 基础

| 概念 | 说明 |
|------|------|
| 架构 | Transformer，参数量可达数千亿 |
| 代表模型 | GPT-3/4, PaLM, LLaMA, BERT |
| 关键能力 | ICL（In-context Learning）、指令理解、CoT 推理 |
| 具身扩展 | PaLM-E, Voyager, VoxPoser, Embodied language models |

**具身相关代表**：

- **PaLM-E**：传感器数据直接转交互代码，感知→语言无缝集成
- **Voyager**：自主课程 + 技能库 + 迭代 prompt 生成低层控制代码
- **VoxPoser**：开放指令 + 物体线索 → 生成操作轨迹

### 4.2 传统机器人导航

导航 = **感知 + 定位 + 规划 + 控制** 的多层问题。

| 模块 | 内容 |
|------|------|
| 环境感知 | RGB-D/LiDAR/IMU → 特征与位置信息 |
| 定位 | 位姿跟踪、全局定位、绑架问题 |
| 路径规划 | 起点→终点最优轨迹，避障，动态环境 |
| 有/无地图 | Map-Based vs Mapless（SLAM） |
| 地图类型 | 度量地图（metric）vs 拓扑地图（topological） |

**华师大相关**：You et al. 提出 **Machine Map** 认知框架——机器人导航是空间认知能力，LLM 提供语义理解，Machine Map 提供记忆组织架构。

### 4.3 传统 vs LLM 导航的核心转变

```
传统：传感器 → 几何/拓扑地图 → 规划器 → 控制器
LLM：  多模态输入 → 语义推理 → 语言/符号中间层 → 规划/控制
```

---

## 五、§3 Methodology — 综述方法

### 5.1 文献检索

| 项目 | 内容 |
|------|------|
| 数据库 | ACM DL, IEEE Xplore, Web of Science |
| 关键词 | LLM, robot navigation, embodied intelligence, instruction following, semantic mapping, multi-robot coordination 等 |
| 时间范围 | 2018–2026 |
| 初检 | ~300 篇 → 去重 240 → 筛选后 39 方法 + 31 数据集 = **70 篇** |

### 5.2 纳入/排除标准

**纳入**：
- 使用 LLM 或同等预训练语言模型
- 涉及导航行为（仿真或真机）
- 含自然语言指令处理或语义理解
- 有明确评测指标

**排除**：
- 纯 NLP 无导航/动作执行
- 无实验验证的理论文章
- 无详细任务设定的标准仿真报告
- 非 peer-reviewed（arXiv 广泛引用除外）

### 5.3 四个研究问题（RQ1–RQ4）

| RQ | 问题 | 对应 Section |
|----|------|-------------|
| **RQ1** | LLM 如何将自然语言指令转化为可执行的导航目标与约束？ | §4.2 规划 |
| **RQ2** | LLM 如何增强非结构化环境下的语义地图与环境理解？ | §4.1 感知 |
| **RQ3** | LLM 如何在不确定性下贡献鲁棒决策？ | §4.2+4.3 |
| **RQ4** | LLM 如何通过自然语言交互实现自适应、人在环导航？ | §4.4 交互 |

---

## 六、§4.1 Perception — 感知与语义理解

### 6.1 核心问题

LLM 本身无法「看」——需要 **Converter** 把环境信息转成 LLM 能处理的格式。

### 6.2 三种 Converter 类型

| 类型 | 思路 | 代表 | 输入→输出 |
|------|------|------|-----------|
| **VLM Grounding** | VLM 做视觉-语言 grounding，LLM 解析指令并匹配地标 | LM-Nav, VoxPoser | 图像+指令 → 地标匹配 |
| **NL 描述式** | 感知模块输出转自然语言，供 LLM 统一处理 | Matcha, NavGPT, PixNav | 检测/场景 → 文字描述 |
| **Visual Token** | 图像编码为离散 visual token，投影到 LLM 词嵌入空间 | VQ-GAN, MissionGPT, **Uni-NaVid** | 图像 → token → LLM |

#### 类型 1：VLM Grounding（LM-Nav）

- 用 CLIP 等 VLM 做 grounding
- LLM 解析自由文本指令，匹配指令中的地标描述与机器人观测图像
- **局限**：VLM 可能漏检特定地标（消防栓、水泥搅拌机等）→ 选错路径

#### 类型 2：NL 描述式

**NavGPT**：
- VFM 将视觉信息转为自然语言描述
- 结合导航历史推断当前位置（如看到「冰箱、水槽」+ 历史经过「厨房」→ 推断在厨房）
- **不直接识别房间**，而是基于上下文推理

**PixNav**：
- LLama-Adapter 做图像摘要，输出结构化文本（转向、房间描述、物体描述）
- 比 NavGPT 更结构化，只提取 LLM 需要的核心信息

**E2Map**（特殊）：
- 描述「事件」而非「物体」：碰撞、死路 → 生成情境语言描述
- LLM 情感评估器打分 → 更新环境地图
- 引入「心理状态建模」思路

**BehAV**：
- CLIPSeg 输出标签 + 自然语言 prompt → LLM 分解指令并映射条件概率

#### 类型 3：Visual Token

- VQ-GAN 等将图像分解为离散 visual unit
- 可训练投影矩阵映射到 text embedding 空间
- LLM 直接融合 visual + language token
- **MissionGPT**、**Uni-NaVid** 走此路线，实现端到端导航

### 6.3 代表模型速记

| 模型 | 感知方式 | 特点 |
|------|----------|------|
| NavGPT | 视觉→文字 | 零样本 VLN，逐步推理 |
| PixNav | 结构化文本 | 像素引导 + LLM 高层规划 |
| E2Map | 事件+情感描述 | 动态语义地图，经验记忆 |
| MissionGPT | Visual Token | 感知到动作端到端 |
| BehAV | CLIPSeg 标签 | 视觉-语言关联 + 条件概率 |

### 6.4 Table 1：传统 vs LLM 感知对比

| 维度 | 传统感知 | LLM 感知 |
|------|----------|----------|
| 信息源 | RGB-D/LiDAR/IMU → 几何/拓扑地图 | 多模态 + 文本知识 + 现有地图 |
| 处理方式 | SLAM、特征提取、分割、检测 | LLM 融合感知特征 → 语义描述 |
| 语义理解 | 手工规则或专用模型，语义层弱 | 内在语义推理，关联视觉与指令 |
| 泛化 | 特定环境/任务，跨场景需重训 | 大规模预训练，零样本/跨域 |
| 实时性 | 嵌入式优化，实时好 | 模型大，推理延迟高 |
| 不确定性 | 概率模型（Bayesian、图优化） | 用语言表达不确定性（「可能是出口」） |
| 典型方法 | ORB-SLAM, Cartographer, Mask R-CNN | PaLM-E, LLaVA, SayCan |

### 6.5 Affordance 与约束

LLM 可理解物体的 **affordance**（可怎么用）和 **constraint**（需避什么）：
- VoxPoser：affordance 映射到 3D 价值图 → 合成轨迹
- 例：「停」「避开」「跟着走」；「有点冷，拿保暖的东西」；未见物体的物理特征识别

### 6.6 感知层局限

1. **空间精度有限**：擅长离散符号/语言，3D 点云/深度/连续特征建模不足
2. **环境鲁棒性不足**：对噪声、光照、遮挡容忍度低于传统几何/深度学习
3. **实时性与算力**：难以接入毫秒级闭环控制
4. **物理约束与可验证性不足**：语义推理结果需额外模块验证

**结论**：LLM 感知在跨模态理解与语义推理有独特优势，但在空间精度、鲁棒性、实时性、物理可行性上仍不如传统方法，**不能全替代**传感器融合与深度感知。

---

## 七、§4.2 Planning — 高层规划

### 7.1 目标

将自然语言指令（含时空约束）转为坐标或路径点序列 `(xi, yi, zi)`。

LLM 赋能点：
- 理解指令与环境上下文的语义
- 分解为语义一致的子任务
- 基于上下文跟踪导航进度
- 异常情况下的计划调整（Figure 3）

### 7.2 三种子任务分解范式

| 范式 | 机制 | 代表 | 优缺点 |
|------|------|------|--------|
| **Zero-shot Planning** | 一次生成完整子任务序列，不验证可行性 | 早期 LLM planner | 快但可能不可行 |
| **Recursive Planning** | 逐步 prompt，基于前序子任务生成下一个 | **SayCan** | 价值函数选最可行子任务 |
| **Planning + Feedback** | 生成 + 进度跟踪 + 可行性检查 + 回溯 | SayNav, TAMP | 可 replan，结构复杂 |

#### SayCan（Recursive 代表）

```
LLM 生成候选技能序列
    ↓
价值函数（基于当前场景）评估各技能可行性
    ↓
选择概率最高的下一个子任务执行
```

#### SayNav（Planning + Feedback 代表）

- 在线构建 **3D scene graph** 作记忆
- 已探索房间自动标注节点，避免重复规划
- GPT-4 动态 replan

#### TAMP 路线

- 自然语言 → 中间任务表示（few-shot）
- TAMP 联合求解任务与运动规划
- 自回归 prompt 检测/纠正合成或语义错误

### 7.3 记忆模块

| 类型 | 代表 | 机制 |
|------|------|------|
| LLM 作记忆 | NavGPT, ReMEmbR | 历史观测/访问区域存入 prompt 上下文 |
| 3D Scene Graph | SayNav | 在线建图，房间/物体节点 |
| 事件+情感地图 | E2Map | 碰撞/死路 → 情感评分 → 更新地图 |
| 经验预测地图 | 传统+LLM | 稀疏记忆、终身学习、海马体启发模型 |

### 7.4 Table 2：LLM vs 传统规划对比

| 类别 | 代表 | 优势 | 劣势 |
|------|------|------|------|
| 子任务分解 | DILLM-VLN, Embodied Assistant, LiP-LLM | 语义理解强、适配复杂 NL、动态分解 | 可行性验证不足、效率低、结构复杂 |
| 记忆与回溯 | ReMEmbR, NavGPT, AutoHMA-LLM, SPINE | 无需额外记忆模块、长时任务、动态 replan | 受 context 长度与 prompt 链效率限制 |
| 异常处理 | E2Map, OpenGraph, E2BA | 鲁棒性增强、适配动态环境 | 需外部求解器/监测，实时性有限 |
| 传统 | PDDL + RRT*/PRM | 稳定、逻辑严谨、理论完备 | 缺乏语义理解、replan 成本高、动态环境适应性差 |

### 7.5 核心痛点：指令-环境语义对齐

传统规划两大局限：
1. **高层任务与低层运动缺乏语义连接**：PDDL 等基于逻辑规则，无法将「走到窗边的那张桌子」映射到场景中的具体桌子和窗户
2. **记忆与规划分离**：经验地图、终身学习等模块无法灵活解释新类型 NL 指令

LLM 规划的新范式：
- 将 NL 任务分解为语义一致的中间表示，缓解 task planning ↔ motion planning 接口鸿沟
- 记忆与推理统一，无需额外存储模块

### 7.6 规划层局限

1. 规划精度与可执行性：缺物理约束与动态模型，复杂环境可能产出不可行路径
2. 鲁棒性：对感知噪声、环境变化、模糊指令敏感
3. 泛化：极端场景、长路径、高组合复杂度仍可能失败
4. 实时性：推理延迟高，难高频闭环更新

**结论**：LLM 规划在灵活性与任务理解上有优势，但在物理可行性、鲁棒性、泛化、实时性上**不能全替代**传统规划。

---

## 八、§4.3 Control — 低层控制

### 8.1 传统 vs LLM 控制

| | 传统控制 | LLM 控制 |
|--|----------|----------|
| 机制 | PID + 预定义函数/行为 | 自然语言 → 可执行代码/动作 |
| 安全 | 硬编码限速、限加速度 | 通常无内置安全保证 |
| 代表 | 经典控制栈 | Code-as-Policies |

**Code-as-Policies 三优势**：
1. **灵活性**：策略适配多场景
2. **零训练开销**：直接用现有感知模型，感知提升自然带来控制精度提升
3. **可解释性**：代码形式，便于审查调试

**Prompt 设计**：输入 = API 文档 + 使用示例 + 任务指令。

**技能库扩展（终身学习）**：
- LLM 发现现有技能不够 → 请求人类演示 → 模仿学习 → 加入技能库
- 开放世界学习、持续演化

### 8.2 四条技术路线（Table 3 ★ 核心）

| 路线 | 核心思路 | 代表 | 优势 | 劣势 |
|------|----------|------|------|------|
| **1. Code Generation** | 语言 → 可执行代码 → SDK/API | Code-as-Policies, Instruct2Act | 可解释、零训练、直接用 SDK | 受限于预定义 API；难处理复杂连续轨迹和动态环境 |
| **2. Intermediate Representation (IR)** | 语言 → 关键点/约束/符号任务图 → 规划器优化 | SayPlan, VoxPoser | 语言与轨迹解耦；更安全可靠 | 系统复杂；依赖 IR 设计 |
| **3. Control Tokens** | LLM/VLM 直接输出位姿/速度/关节角 | RT-2, GPT-Pilot, MissionGPT, **Uni-NaVid** | 端到端、低延迟、无中间模块 | 数据需求极大；泛化有限；黑盒；无物理约束保证 |
| **4. Hybrid** | LLM 高层分解/策略；传统控制器低层轨迹 | LLM-TAMP, LangMPC | 灵活+可靠；复杂动态约束 | 接口复杂；需调度；软硬件开销大 |

### 8.3 路线选择直觉

| 需求 | 倾向 |
|------|------|
| 快速 demo、有现成 API | 路线 1 |
| 安全最重要、有操作任务 | 路线 2 |
| 数据多、端到端、连续导航 | 路线 3 |
| 任务长且复杂 | 路线 4 |

### 8.4 控制层五大挑战

1. **连续空间表示难**：LLM 擅长离散 token，3D 连续轨迹建模不成熟
2. **安全约束无保证**：输出可能物理不可行，需外部优化器过滤
3. **样本效率低**：RT-2 等需海量跨模态数据
4. **实时性差**：LLM 推理延迟高，难毫秒级闭环；适合高频指令→低频轨迹规划
5. **可解释性不足**：端到端预测仍是黑盒；缺标准化评测框架

### 8.5 未来方向

- 多模态 Transformer + 物理先验 → 统一语言-视觉-运动空间
- 「语言控制中间层」→ 运动意图可解释、可自修正
- 数据驱动 + 符号推理融合 → 语义一致动态决策
- 从「命令执行」→「语义决策」

---

## 九、§4.4 Interaction — 人机交互

### 9.1 为什么需要

VLM 语义理解**模糊**——例如识别「绿色草地」但不知道是否为指令中的「足球场」。LLM 可补常识推理与消歧。

### 9.2 能力

- 更新语义地图
- 消除语义歧义
- 检测地面类型（「湿草地→高阻抗」）
- 语音→文本→LLM 对话交互
- 捕获人类意图，调整导航行为

### 9.3 典型交互方式

| 方式 | 代表 | 说明 |
|------|------|------|
| 语言 + 草图 | **LIM2N** | 语言或手绘路径引导；草图补充语言难以描述的空间信息 |
| 对话澄清 | CVDN, DialFRED | 多轮对话消除歧义 |
| VR 远程操控 | HRC, Zhong et al. | 人类通过 VR 远程监督/引导，增强透明度 |

**LIM2N**：Introduction 代表工作；LLM 角色 = Instruction Parser + HCI Interface；对应 **RQ4**。

---

## 十、§4.5 Coordination — 多机器人协同

### 10.1 为什么用 LLM

单 agent 局限 → 多 agent 协作（主动建图、探索、搜索）。MARL/图学习缺乏常识；LLM 含更丰富 prior（如「厨房通常在深处」）。

环境观测 → 语言输入 → LLM 通信与决策（MAS）。

### 10.2 两种架构

| 类型 | 代表 | 机制 | 优点 | 缺点 |
|------|------|------|------|------|
| **集中式** | Co-NavGPT, [107] | LLM 看所有 agent 观测/历史/进度 → 统一分配任务 | 小团队协调好 | 团队变大 → 通信/信息处理负担爆炸 |
| **分布式** | **CoELA** | 每 robot 自主；五模块：Observation → Belief → Communication → Reasoning → Planning | 可扩展 | 难保证全局最优 |

**CoELA 五模块模板**：
```
Observation → Belief → Communication → Reasoning → Planning
   感知        信念        语言通信        LLM推理       行动规划
```

---

## 十一、§4.6 Summary — 三环境分类（Table 4）

### 11.1 Indoor（室内）— VLN 主战场

**特点**：
- 房间-物体有位置常识（杯子在厨房/餐厅）
- 路径相对短（R2R 平均 ~6 步）
- 目标常为找物体或到某房间

**LLM 价值**：常识推理——「容器→杯子/瓶子→通常在厨房」

**代表方法（Table 4 节选）**：

| 方法 | LLM 角色 | 应用 |
|------|----------|------|
| NavGPT | Path Planner, Controller | Zero-Shot VLN |
| A2Nav | Instruction Parser | Zero-Shot VLN |
| ATLAS | Path Planner | Zero-Shot VLN |
| PixNav | High-Level Planner | Zero-Shot ObjectNav (RGB) |
| ChatNav | Common Sense Logic | 未知环境目标导航 |
| DILLM-VLN | Instruction Parser | 轻量化多模态导航 |
| MissionGPT | Instruction Parser | 感知→动作端到端 |
| Co-NavGPT | Global Planner (Multi-Robot) | 多机协同导航 |
| LIM2N | Instruction Parser, HCI | 多模态交互导航 |
| E2Map | High-Level Planner | 经验动态语义地图 |
| SayNav | Path Planner | 多物体导航 |

### 11.2 On-road（道路/街景）

**特点**：
- 路径极长（平均 ~40 步，约为 Indoor 6–7 倍）
- 复杂路口（三/四/五岔）
- 需持续地标识别与长时程语言理解
- 需考虑人类行为与社交规范

**代表**：VELMA, DriVLMe, Talk2Nav

### 11.3 Off-road（越野/户外）

**特点**：
- 地形多变（草地、泥地、岩石）
- 无规整房间/道路结构
- 人类经验难形式化（「雨后草地滑」「岩石路颠簸」）

**LLM 价值**：将人类经验翻译为决策信息（wet grass → high impedance）

**代表**：LM-Nav, KiteRunner, BehAV, ReMEmbR, UAV-VLN, UAV-VLA, osmAG

### 11.4 三环境对比

| 维度 | Indoor | On-road | Off-road |
|------|--------|---------|----------|
| 平均步数 | ~6 | ~40 | 很长 |
| 核心挑战 | 物体/房间常识 | 地标+长时记忆 | 地形语义+人类经验 |
| 典型平台 | 地面机器人 | 街景/自动驾驶 | 无人机、越野车 |
| VLN 相关度 | ⭐⭐⭐ | ⭐ | ⭐ |

---

## 十二、§5 Dataset and Simulators — 数据集（Table 5）

### 12.1 四大类

1. **语义信息数据集**：帮机器人理解指令和场景含义
2. **视觉特征数据集**：帮机器人「看」
3. **多模态融合数据集**：多种信息融合
4. **环境交互数据集**：训练与环境交互、对话

### 12.2 必记数据集（VLN 相关）

#### R2R（2018）— VLN 开山

| 项目 | 内容 |
|------|------|
| 规模 | 21,567 条 NL 指令 |
| 环境 | Matterport3D 室内仿真 |
| 特点 | **离散导航**（viewpoint 图节点跳转，teleport） |

#### VLN-CE（2020）— 连续环境 ★ Uni-NaVid 主 benchmark

| 项目 | 内容 |
|------|------|
| 基础 | R2R 轨迹映射到 Matterport3D **连续空间** |
| 指令 | 与 R2R 相同 21,567 条 |
| 特点 | **连续控制**（velocity control，有碰撞物理） |

**R2R vs VLN-CE**：

| | R2R | VLN-CE |
|--|-----|--------|
| 移动 | 离散节点跳转 | 连续自由移动 |
| 动作 | 选邻居节点 | 前进/左转/右转/停止 |
| 碰撞 | 无 | 有 |
| 真实感 | 低 | 高 |
| 难度 | 较低 | 更高 |

#### RxR（2020）— 多语言长路径

| 项目 | 内容 |
|------|------|
| 规模 | 126,000 条指令 |
| 语言 | 英语 + 印地语 + 泰卢固语 |
| 特点 | 路径更长更绕、语言更自然详细 |

#### HM3D / HM3DSEM

| | HM3D (2021) | HM3DSEM (2023) |
|--|-------------|----------------|
| 规模 | 1,000 真实建筑场景 | 142,646 语义标注物体 |
| 用途 | ObjectNav、通用导航 | 语义理解、场景图 |

#### 其他重要数据集

| 数据集 | 一句话 | 环境 |
|--------|--------|------|
| REVERIE | 导航 + 远程物体指代 | Indoor |
| ALFRED | 家务操作（导航+交互） | Indoor (AI2-THOR) |
| DialFRED | ALFRED + 主动提问消歧 | Indoor |
| CVDN | 对话式导航 | Indoor |
| Matterport3D | 90 场景 3D 扫描，R2R 基础 | Indoor |
| AI2-THOR | 可交互 3D 仿真 | Indoor |
| TOUCHDOWN | 纽约街景户外导航 | On-road |
| Gibson | 真实空间扫描仿真 | Indoor |
| Open X-Embodiment | 21 机构 100 万+ 真机轨迹 | 通用 |

### 12.3 数据集关系树

```
Matterport3D
├── R2R (离散 VLN)
├── VLN-CE (连续 VLN) ← Uni-NaVid
├── RxR (多语言长路径)
├── REVERIE (远程指代)
└── CVDN (对话)

HM3D → ObjectNav, HM3DSEM
AI2-THOR → ALFRED, DialFRED, IQA
Google Street View → TOUCHDOWN, Talk2Nav
```

### 12.4 Table 5 读法

列：Name | Year | Size | Word | Type | Environment | Robot | Vehicles | UAV | Heuristic | Stationary

- **Heuristic**：轨迹由启发式/人工生成
- **Stationary**：固定位置/视角（如 Matterport3D 全景）

---

## 十三、§6 Evaluation Metrics — 评价指标（Table 6）

### 13.1 核心指标

#### SR（Success Rate，成功率）

```
SR = 成功任务数 / 总任务数
```

- 成功 = episode 结束时离目标 ≤ 阈值（通常 3m）
- 直观，但不考虑路径效率

#### SPL（Success weighted by Path Length）— VLN 最常用

```
SPL = (1/N) × Σ [ Si × min(Pi, Li) / Li ]

Si = 任务 i 是否成功 (1/0)
Pi = 实际路径长度
Li = 最短路径长度
```

- 成功且路径最优 → 1.0
- 成功但绕路 → < 1.0
- 失败 → 0
- **SPL ≤ SR 恒成立**

#### OSR（Oracle Success Rate）

- 路径上**任意时刻**曾接近目标即算成功
- OSR ≥ SR；差距 = 「路过但没停对」的比例
- NavGPT R2R：SR=34%, OSR=42% → 8% 路过但未停对

#### DTG（Distance to Goal）

- episode 结束时到目标的测地线距离（连续值，越小越好）
- 失败任务也反映「差多远」

#### 其他指标

| 指标 | 含义 |
|------|------|
| PL / TL | 路径/轨迹总长度，越短越好 |
| RGS | Remote Grounding Success，ObjectNav 找正确物体实例 |
| RGSPL | RGS 的路径效率版 |
| KPA | Key Point Accuracy，关键决策点正确率 |

### 13.2 指标关系

```
SR（到没到） + 路径效率 → SPL（VLN 主指标）
OSR（中途有没有路过）
DTG（最终差多远）
RGS/RGSPL（ObjectNav 变体）
```

### 13.3 Table 6 读法（★ 重要）

**规则 1：环境不同，不可横比**

```
NavGPT  R2R  SR=34.0%   vs   ChatNav  HM3D  SR=82.6%
→ 不能得出 ChatNav 比 NavGPT 强 2.4 倍
```

**规则 2：同类环境内比**

R2R 上：NavGPT 34.0% < DILLM-VLN 49.4%，但 DILLM-VLN SPL 仅 0.44%（路径效率极差）

**规则 3：注意 LLM 型号**

SayNav + GPT-3.5 → 60.32% vs + GPT-4 → 80.62%

**规则 4：Real-world vs Simulator 不可直接比**

### 13.4 Table 6 性能节选（同环境可比部分）

| 方法 | 环境 | SR | SPL | LLM |
|------|------|-----|-----|-----|
| A2Nav | RxR | 16.80 | 6.30 | GPT-3 |
| NavGPT | R2R | 34.00 | 29.00 | GPT-4 |
| DILLM-VLN | R2R | 49.4 | 0.44 | ChatGLM-6B |
| PixNav | HM3D | 37.9 | 20.5 | GPT-4+LLamaAdapter |
| ChatNav | HM3D | 82.6 | 49.5 | GPT |
| Co-NavGPT | HM3D | 75.7 | 44.8 | GPT-3.5-turbo |
| SayNav | AI2-THOR | 84.09 | 36.00 | GPT-4 |
| MoMa-LLM | Real-world | 97.70 | 63.60 | GPT-4 |

**注**：Uni-NaVid（RSS 2025）不在 Table 6 中；VLN-CE R2R SR=47.0%, SPL=42.7% 可作参照。

---

## 十四、§7 Challenges — 五大挑战

### 14.1 空间推理能力弱

- LLM 擅长序列建模，**不天生理解 3D 空间**
- ChatGPT-3.5 处理 3D 轨迹需特殊 prompt
- 缓解：Visual Token、IR 中间表示、Hybrid

### 14.2 视觉融合兼容性差

- 纯文本不够；GPT-4V 等多模态仍限制高分辨率细节
- 视觉→文字有信息损失（NavGPT 瓶颈）
- 缓解：Visual Token 端到端、多模态 Transformer

### 14.3 实时性与可靠性矛盾

- LLM 需大量算力；移动机器人边缘平台资源/延迟/功耗受限
- 导航需感知-规划-控制紧耦合、有界响应时间
- 缓解：模型压缩、轻量 adapter、分层设计；但常牺牲推理深度
- **核心矛盾**：语义智能 vs 低延迟具身执行

### 14.4 幻觉与物理世界一致性

- LLM 基于文本统计规律，**无直接物理 grounding**
- 表现：引用不存在物体、错误空间关系、物理不可行计划
- 缓解：Semantic mapping、状态验证、规则安全约束、Hybrid

### 14.5 人机交互中的指令歧义

- NL 固有模糊、上下文依赖、欠指定
- 「门边的椅子」「靠近一点」需共享空间理解
- LLM 无法在无 perceptual grounding 下完全消歧
- 交互澄清带来延迟与复杂度
- 缓解：uncertainty-aware 推理、grounding 策略、自适应对话

### 14.6 综述总判断

> 当前最大瓶颈是 **grounding**——LLM 输出与物理世界的对齐。  
> LLM 常作为导航模型的**组件**而非端到端系统，尤其户外任务，限制效率与成功率。  
> 需要更大规模、覆盖复杂环境的数据集。

---

## 十五、§8 Conclusions — RQ 答案与未来方向

### 15.1 RQ1：语言 → 可执行导航目标

| 解法 | 代表 | 机制 |
|------|------|------|
| Prompt 推理 + 子目标分解 | **NavGPT** | 视觉→文字→逐步 CoT 推理→下一动作 |
| 程序合成 | **ProgPrompt** | NL → 结构化程序/伪代码 → 技能序列/API |
| LLM + 技能库 + Affordance | **SayCan** | LLM 候选技能 + 价值函数可行性打分过滤 |
| 端到端隐式映射 | **Uni-NaVid** | Visual Token + VLA 直接出动作 token |

**NavGPT 示例**：
```
「带我去厨房里的冰箱」
→ 走到厨房门口 → 进入厨房 → 沿右墙前进 → 接近冰箱
```

### 15.2 RQ2：语义地图与环境理解

| 解法 | 代表 | 机制 |
|------|------|------|
| Semantic SLAM | VLN + 语义标签 | 几何地图 + 物体/房间/功能区语义 |
| 多模态历史融合 | **HAMT** | 历史观测 + 语言指令编码，长程 VLN 里程碑 |
| 交互式多模态补充 | **LIM2N** | 语言 + 草图/对话补充单一观测 |

**E2Map**：事件级语义 + 情感评估 → 动态地图更新。

### 15.3 RQ3：不确定性下鲁棒决策

| 解法 | 代表 | 机制 |
|------|------|------|
| Hybrid 混合决策 | LLM-TAMP | LLM 高层 + 规划器/MPC 低层 + 接口迭代 |
| Affordance/Value 打分 | **LiP-LLM** | LLM 提议 → 价值函数估计成功概率 → 只执行高分动作 |
| 在线监控 + 重规划 | 多种系统 | 检测偏离/失败 → 触发 replan 或请求新解读 |

### 15.4 RQ4：人机协同导航

| 解法 | 代表 | 机制 |
|------|------|------|
| 对话澄清 | CVDN, DialFRED | 指令不清时主动提问 |
| RLHF / Human-in-the-Loop | 多种 | 人类反馈微调 LLM/策略/价值函数 |
| 多模态交互 | **LIM2N** | 语言 + 草图/手势/指向 |
| 信任与错误恢复 | 早期探索 | 解释决策、可视化进度、出错回退 |

**RQ4 判断**：有进展，但信任构建、错误恢复、语义对齐仍需深入；「人-机共驾」是中期目标。

### 15.5 未来三方向

| 层面 | 内容 |
|------|------|
| **数据** | 动态场景、长时程、真人机交互记录、失败/近失案例、详细语义标注 |
| **算法** | 分层 Hybrid；不确定性量化；运行时验证；可解释性；高效长期记忆；交互策略优化 |
| **评测** | 统一 benchmark；综合 SR/SPL/安全/交互质量/鲁棒性/可解释性 |

**时间尺度**：
- 短期：可用性、安全性、用户信任
- 中期：可迁移鲁棒语言驱动框架，人-机共驾
- 长期：可验证、可解释、跨平台通用导航系统

---

## 十六、已读论文在 Taxonomy 中的坐标

### 16.1 Uni-NaVid

```
§4.1 感知  → Visual Token (EVA-CLIP)
§4.2 规划  → 被 VLA 端到端吞掉
§4.3 控制  → Control Tokens (VLA)
环境       → Indoor
Benchmark  → VLN-CE R2R/RxR, HM3D ObjectNav, MP3D-EQA
Table 3    → 路线 3
```

### 16.2 NoMaD

```
§4.3 控制  → 扩散策略（非 LLM，综述未单列）
可补分类   → 生成式探索-导航统一控制
与 Uni-NaVid 互补：探索能力 + 连续轨迹 vs 语言理解 + VLA
```

### 16.3 NavGPT

```
§4.1 感知  → 描述式 (VFM→文字)
§4.2 规划  → 零样本 Path Planner
§4.3 控制  → 隐含
Table 6    → R2R SR=34.0%, SPL=29.0%, OSR=42.0%
```

### 16.4 VLN Survey (LAW)

```
专精 VLN；World / Human / Agent 三维
与本文互补：VLN Survey 说「VLN 是什么」，FLM 综述说「LLM 怎么帮导航」
```

### 16.5 对比表

| | NavGPT | Uni-NaVid | NoMaD |
|--|--------|-----------|-------|
| 感知 | 视觉→文字 | Visual Token | 视觉编码 |
| 规划 | LLM 逐步推理 | VLA 端到端 | 目标条件/探索 |
| 控制 | 隐含动作 | Control Tokens | 扩散轨迹 |
| 语言 | ✅ | ✅ | ❌ |
| 环境 | R2R 离散 | VLN-CE 连续 | 通用移动 |
| SR 参照 | 34.0% (R2R) | 47.0% (VLN-CE R2R) | — |

---

## 十七、与 VLN 研究的对接

### 17.1 推荐研究定位

> **连续环境 VLN-CE 下的轻量化 / 探索增强 / 部署友好**

### 17.2 三个 CCF C 可行方向

| 方向 | 对应综述 | 要点 |
|------|----------|------|
| **A. 长程记忆效率优化** ★首选 | 挑战3 + RQ2；Uni-NaVid Token Merging | 自适应 τ、重要性加权、token budget |
| **B. 探索-导航切换** | NoMaD + Uni-NaVid；RQ3 | 指令模糊时探索，明确时导航 |
| **C. 开源 MLLM 零样本 VLN-CE** | NavGPT + DILLM-VLN | 创新偏弱，偏系统型 |

### 17.3 华师大线对应

| FLM 方向 | 代表 | 切法 |
|----------|------|------|
| 室内安防 + 轻量混合 | DILLM-VLN | 轻量化 VLA 部署 |
| 长时程记忆 | E2Map, ReMEmbR | 改进 Token Merging |
| 对话消歧 | DialFRED, CVDN | ambiguous instruction |

### 17.4 Follow-up 精读三篇

1. **NavGPT** (AAAI 2024) — 零样本 VLN 范式、能力下限
2. **PixNav** (ICRA 2024) — 像素引导 + LLM ObjectNav
3. **SayNav** — 3D scene graph + 动态 replan 上限

---

## 十八、关键术语表

| 术语 | 英文 | 含义 |
|------|------|------|
| FLM | Foundation Language Models | 基础语言模型 |
| VLN | Vision-and-Language Navigation | 视觉语言导航 |
| VLN-CE | VLN in Continuous Environments | 连续环境 VLN |
| VLA | Vision-Language-Action | 视觉-语言-动作统一模型 |
| Converter | — | 感知层多模态→LLM 可处理格式的转换器 |
| IR | Intermediate Representation | 中间表示 |
| Control Tokens | — | LLM/VLM 直接输出的动作/运动参数 token |
| SPL | Success weighted by Path Length | 路径加权成功率 |
| SR | Success Rate | 成功率 |
| OSR | Oracle Success Rate | 中途曾接近目标即算成功 |
| DTG | Distance to Goal | 终点到目标距离 |
| Affordance | — | 物体可供性（可怎么用） |
| TAMP | Task and Motion Planning | 任务与运动联合规划 |
| ICL | In-context Learning | 上下文学习 |
| CoT | Chain-of-Thought | 思维链推理 |
| Semantic SLAM | — | 带语义层的 SLAM |
| MAS | Multi-Agent System | 多智能体系统 |
| LAW | Language-Agent-World | VLN Survey 三维框架 |

---

## 十九、文献综述可直接使用的表述

### 19.1 背景段

> 随着大语言模型（LLM）在语义推理、指令理解和零样本泛化方面展现出的强大能力，机器人导航正经历从「低层感知驱动」到「语义推理驱动」的范式转变（Pan et al., 2026）。在视觉语言导航（VLN）领域，这一转变体现为从早期的 Seq2Seq 离散图导航，到基于 Transformer 的连续环境 VLA 端到端导航。

### 19.2 现状段（Taxonomy 浓缩）

> 现有 LLM 导航方法可沿感知、规划、控制、交互和协同五个阶段分类（Pan et al., 2026）。在感知层，方法从视觉→文字描述（NavGPT）发展到 Visual Token 直接编码（Uni-NaVid）；在规划层，从零样本 CoT 推理到 3D 场景图动态规划（SayNav）；在控制层，形成代码生成、中间表示、Control Tokens 和 Hybrid 四条路线，其中 VLA 端到端控制成为当前主流。然而，现有方法仍面临空间推理弱、视觉融合差、实时性不足、LLM 幻觉和指令歧义五大挑战。

### 19.3 挑战段

> Pan 等（2026）指出，LLM 导航当前最大瓶颈在于 grounding 机制——LLM 的语义推理输出与物理世界执行之间存在根本差距。具体表现为：空间推理精度不足、多模态视觉融合有限、边缘部署实时性矛盾、语言幻觉导致物理不可行计划，以及自然语言指令的固有歧义。这些挑战表明，LLM 目前更适合作为导航系统的语义推理组件，而非独立的端到端控制器。

---

## 二十、自测清单

### 20.1 结构理解

- [ ] 说出 8 个 Section 各讲什么
- [ ] 画出 Figure 1 结构树
- [ ] 解释 Figure 2 taxonomy 五大模块

### 20.2 技术理解

- [ ] 三种 Converter 各举一例
- [ ] 三种 Planning 范式及代表
- [ ] 四条 Control 路线及代表
- [ ] 集中式 vs 分布式多机协同
- [ ] Indoor / On-road / Off-road 核心差异

### 20.3 数据与指标

- [ ] R2R vs VLN-CE 本质区别
- [ ] SR、SPL 公式含义及关系
- [ ] Table 6 为什么不能跨环境横比
- [ ] 说清 5 个 Indoor VLN 方法及 LLM 角色

### 20.4 RQ 与挑战

- [ ] 用 Own words 回答 RQ1–RQ4
- [ ] 五大挑战各说一点
- [ ] Uni-NaVid / NoMaD / NavGPT 在 taxonomy 中的位置

### 20.5 研究对接

- [ ] FLM 综述 vs VLN Survey 有何不同
- [ ] 你的 CCF C 方向 A 如何对应综述挑战
- [ ] Follow-up 三篇各解决什么问题

---

## 二十一、附录：全栈 Pipeline 串讲示例

**指令**：「去厨房拿红色杯子，别碰地上的玩具。」

```
① §4.1 感知
   摄像头 → 「走廊、厨房入口、地上积木、桌上两个杯子」

② §4.4 交互（若需要）
   「桌上有两个红色杯子，哪个？」→ 用户：「左边那个。」

③ §4.2 规划
   LLM 分解：去厨房 → 绕开积木 → 定位左杯 → 抓取

④ §4.3 控制（Hybrid 例）
   LLM 出子任务；MPC 算各步轨迹

⑤ §4.5 协同（若多机）
   集中式 LLM：A 去厨房拿杯，B 在客厅等候
```

---

## 二十二、学习阶段索引

| 阶段 | 内容 | 本笔记章节 |
|------|------|-----------|
| 0 | 准备 | §一、§二 |
| 1 | 全局框架 §1–3 | §三、§四、§五 |
| 2 | 感知+规划 §4.1–4.2 | §六、§七 |
| 3 | 控制+交互+协同 §4.3–4.5 | §八、§九、§十 |
| 4 | 环境+数据集 §4.6+§5 | §十一、§十二 |
| 5 | 指标+挑战+结论 §6–8 | §十三、§十四、§十五 |
| 6 | 对接 VLN 研究 | §十六、§十七 |

---

*本笔记配合 `FLM导航综述分阶段学习计划.md` 使用；更细的 VLN 实施路径见 `VLN研究方向实施路径.md`。*
