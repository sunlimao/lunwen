# IP-Budget：指令阶段感知的自适应视觉历史预算

> **状态**：2026-07-27 · v3.1 精华整合版 · **Conditional Go**  
> **权威路径**：本文件；两年总规划见 `学习笔记/VLN研究方向实施路径.md`  
> **投稿与参会决策**：以 [`CCF-C论文方向与2027投稿参会规划.md`](../../CCF-C论文方向与2027投稿参会规划.md) 为准  
> **工作标题（暂定）**：*Instruction-Stage-Aware Visual Memory Budgeting for Efficient Vision-Language Navigation*  
> **中文**：面向高效视觉语言导航的指令阶段感知视觉历史预算  
> **整合说明**：吸收外部 v3.0 的证伪链与公平实验设计；不照搬其全部扩展模块

| 项 | 设定 |
|----|------|
| 目标 | **1 篇稳妥可投的 CCF-C**（不承诺录用；先保证完整故事+可复现实验） |
| 节奏 | **约 5–7 个月**出可投稿稿（非 1–2 月激进快投） |
| 真机 | 默认 **L0**；方法稳定后可选 L1 加分，不做 L2 |
| 会址偏好 | **中国 > 近邻易出行（新/柬/日韩等）> 欧美**（见 §六） |

---

## 〇、总策略（第一次写小论文怎么稳）

### 0.1 结论（先看这 8 行）

1. **不搞 1–2 月交稿**：在职 15–20h/周 + 第一次写会文，激进节奏极易环境卡死或稿件空心。  
2. **锚定 2027 上半年截稿窗**：给环境、实验、英文写作各留缓冲。  
3. **主投优先会址友好**：国内 **PRCV**、亚洲 **ICIP 2027（新加坡）**；不把 WACV 当作 CCF-C。  
4. **方法只做可插拔小模块**：冻结 NaVid/Uni-NaVid；先做阶段标签与分层保留，不确定性只作二阶段增强。  
5. **成功标准看「完整可投」**：主表+消融+效率列+诚实限制段，不追全面 SOTA。  
6. **环境是第一风险**：Habitat/权重不通就不进入「冲稿」心态。  
7. **写作按模板填空**：贡献句 ↔ 表行一一对应（第一次写尤其重要）。  
8. **被拒有退路**：同一稿改投下一档亚洲/国内 C，不推倒重来。

### 0.2 与「激进快投」的区别

| 维度 | 激进（已放弃作主节奏） | **稳健（本文默认）** |
|------|------------------------|----------------------|
| 交稿目标 | 4–8 周 | **2027 春前后**对准 CFP |
| 评测规模 | 子集即可硬投 | 子集调通 → **尽量 val-unseen 主表** |
| 阶段模块 | 仅 A0 | A0/Oracle 先行；数字不够再开 A1 |
| 写作 | 赶出来就投 | 留 **3–4 周**打磨英文与图表 |
| 会址 | 谁先截稿投谁 | **先筛会址/签证，再倒推实验截止日期** |

### 0.3 投 C 成功门槛（稳健版）

1. 主表：官方 Merging、最佳固定预算、时间调度、IP-Budget M1；近期偏置/相关性对照视兼容性补充。  
2. 主比较必须匹配 Avg Visual Tokens（建议误差 **±3%**），不能用更宽松预算换准确率。  
3. 消融至少含 Time、Shuffle、Oracle；M2 若进入主表，再补 uncertainty 消融。  
4. 效率报告 Avg/Peak tokens 与 p50/p95 延迟，且延迟计入阶段估计器开销。  
5. 导航需同预算下优于最强非阶段基线，或相对官方 Merging 节省 ≥15% 且 SR 下降 ≤2pp。  
6. SR/SPL 使用相同 episode 集，并报告 episode-level paired bootstrap 95% CI。  
7. 限制段诚实：token 降低但延迟不降时，不声称 wall-clock 加速。  

### 0.4 创新点自检（skill：innovation-checklist）

| 维度 | 本工作 | 是否过线 |
|------|--------|----------|
| 问题新 | 匹配总预算下，检验**语义阶段是否超越时间/近期偏置/相关性** | ⚠️ 需 Kill Test |
| 方法新 | 阶段标签 + completed/current 分层保留 + safety floor | ⚠️ 需与 VLN-Cache 切割 |
| 验证新 | 同预算 Pareto、Time/Shuffle/Oracle、真实延迟开销 | ✅ 可形成证据特色 |

最近邻风险：`VLN-Cache` 已研究语义动态感知缓存，`NavFoM/BATS` 已研究固定 token 预算下的近期偏置采样。因此不再使用“首次将进度用于记忆压缩”“现有方法均为固定压缩”等绝对表述。

---

## 一、问题与站位

### 1.1 一句话问题

在冻结的 RGB-only VLN-CE 主干和**匹配平均视觉 token 预算**的条件下，指令阶段信号能否指导历史保留，并获得优于固定预算、时间调度和近期偏置策略的导航—效率权衡？

需要回答三个可证伪子问题：

1. 理想阶段信号是否存在足够的性能上限（Oracle Headroom）？
2. 阶段收益是否超越归一化时间和近期偏置，而非预算波动本身？
3. 阶段估计错误如何影响 SR/SPL、延迟和失败模式？

### 1.2 切割表（Intro 必写）

| 工作 | 对方 | 本工作 |
|------|------|--------|
| Uni-NaVid Merging | 固定 τ≈0.95，三层合并 | 不改骨干；改 **budget 调度** |
| **VLN-Cache (2026)** | 视觉/语义动态感知 token caching，语义转移时抑制复用 | 显式匹配总预算；研究**分阶段历史保留**与 Stage-vs-Time 对照 |
| **NavFoM/BATS** | 固定 token 预算下按遗忘曲线偏向近期帧 | 用作 Recency 对照，检验语义阶段的独立价值 |
| StreamVLN / Efficient-VLN | 流式上下文、剪枝、缓存与训练效率 | 研究特定预算调度变量，不声称通用流式架构创新 |
| AwareVLN | 进度 → 推理/CoT | 进度 → **token 预算** |
| Time / Relevance 策略 | 不使用显式阶段语义 | 主实验中的反事实控制 |

### 1.3 贡献三件套

1. **问题**：形式化匹配平均 token 预算下的 instruction-stage-aware memory budgeting。  
2. **方法**：阶段标签驱动 completed/current 历史分层保留，并设置 recent safety floor；不确定性扩容为可选增强。  
3. **验证**：用 Fixed/Time/Recency/Relevance/Shuffle/Oracle 对照和 Pareto 曲线，检验阶段语义的独立价值。

---

## 二、方法：IP-Budget

### 2.1 流水线

```
指令 I
  └─► 离线分段 → 子目标 G={g1…gK}

观测 o_t → 冻结编码 + 冻结 VLA（NaVid / Uni-NaVid）
  ├─► StageEstimator → q_t(k), k_t, u_t, δ_t
  └─► BudgetPolicy → (B_short, B_long)
        → OnlineMerge(τ=0.95) + Stage-aware EnforceBudget
             ├─ current-stage high-resolution memory
             ├─ completed-stage anchors
             └─ recent safety window
        → 动作 a_t（冻结策略头）
```

**硬约束**：不碰 Vicuna/EVA 全量微调；单卡 4090 可评测；第一版以零训练规则为主；主实验固定原始 \(\tau=0.95\)，避免把动态阈值和动态预算混在一起。

### 2.2 模块 A：阶段估计

| 档 | 做法 | 稳健节奏 |
|----|------|----------|
| **A0** | 规则切段 + CLIP/EVA 图文相似度 + 单调/有限回退状态机 → 阶段后验 \(q_t(k)\) | **部署版起点** |
| **A1** | 小进度头，监督归一化路程或可靠阶段对齐 | A0 噪声大且 Oracle 有 headroom 时再开 |
| **A2** | Trajectory-Progress Oracle | **先于完整方法执行的 Kill Test** |

记录 \(k_t=\arg\max_k q_t(k)\)、阶段不确定性 \(u_t\) 和转移脉冲 \(\delta_t=\mathbb{1}[k_t\ne k_{t-1}]\)。

**标签口径**：R2R-CE 不天然提供与自定义子指令一一对应的阶段真值。由轨迹位置映射得到的是 proxy/oracle，不得写成 ground-truth stage accuracy；没有可靠对齐标签时，阶段 Accuracy/F1 只作诊断。

### 2.3 模块 B：分阶段历史保留

| 记忆区 | 保留策略 |
|--------|----------|
| Current-stage | 保留较高时间分辨率，优先保留与当前子指令相关的 token |
| Completed-stage | 每个已完成阶段保留最低数量 landmark/anchor |
| Recent safety window | 无论阶段估计如何，强制保留最近 \(W_{\min}\) 步 |
| Transition reserve | 仅 M2：高不确定性或阶段切换时临时扩充预算 |

| 版本 | 组成 | 定位 |
|------|------|------|
| M0 | 原始 Merging / 固定预算 | 基线 |
| **M1** | 阶段标签 + completed/current 分层 + safety floor | **首篇最小主方法** |
| M2 | M1 + transition uncertainty | M1 通过 Kill Test 后再加 |
| M3 | recovery signal 或动态 \(\tau\) | 后续工作，不进入首轮必做 |

### 2.4 工程接入

| 对象 | 优先级 |
|------|--------|
| Uni-NaVid / NaVid Online Token Merging | P0 |
| NaVid-VLN-CE / Habitat 评测 + **token 日志** | P0 |
| NoMaD 观测窗口（环境长期失败时的 D2 降级） | P2 |

```text
for t in episode:
    feat_t = encode(o_t)
    q_t, k_t, u_t = StageEstimator(I, memory, feat_t)
    delta_t = int(k_t != k_prev)
    B_s, B_l = BudgetPolicy(k_t, u_t, delta_t)
    memory = OnlineMerge(memory, feat_t, tau=0.95)
    memory = TagStage(memory, k_t)
    memory = EnforceStageBudget(memory, B_s, B_l, W_min, M_anchor)
    a_t = Policy(I, memory)
```

---

## 三、实验方案（稳健完整）

### 3.1 任务与数据

| 项 | 设定 |
|----|------|
| 任务 | VLN-CE，仅 RGB |
| 主数据 | **R2R-CE**；10–20 ep 调试；train/val-seen 校准；冻结后一次性 val-unseen 主表 |
| 辅数据（可选） | RxR-CE 预先固定子集，或在 R2R-CE 按子指令数分层；不设为首篇硬门槛 |
| 指标 | SR/SPL；Avg/Peak tokens；p50/p95 latency；估计器开销；可选显存 |
| 训练 | 默认无；A1 仅训进度头 |

严禁在 val-unseen 上试跑后继续调预算、阈值或分段规则。算力不足使用子集时，必须事先固定 episode 列表和随机种子。

### 3.2 基线与消融

| ID | 配置 | 作用 |
|----|------|------|
| B0 | Original Merging | 原始导航与效率参考 |
| B1 | Fixed Budget Sweep | 找出每个预算档最强固定基线 |
| B2 | Normalized-Time Schedule | 检验阶段收益是否只是时间调度 |
| B3 | **IP-Budget M1** | 最小主方法 |
| B4 | Shuffled/Permuted Stage | 排除预算波动本身的作用 |
| B5 | Oracle Stage | 估计信号上限 |
| B6 | Recency/BATS-style | **推荐补充**；检验近期偏置是否足够 |
| B7 | Stage-agnostic Relevance | 代码兼容时补充；不得伪称 VLN-Cache 复现 |

公平协议：成对比较的 Avg Tokens 差异控制在 ±3%；硬件、精度、warm-up、episode 列表一致；延迟计入 StageEstimator 与 EnforceBudget。

### 3.3 论文图表清单（第一次写会用）

| 编号 | 内容 |
|------|------|
| 图 1 | 总览：阶段估计 → 分层历史 → 预算 |
| 图 2 | SR/SPL—Avg Tokens Pareto 曲线 |
| 表 1 | 同预算主结果：SR/SPL + tokens + p50/p95 latency |
| 表 2 | Time/Shuffle/Oracle/M1/M2 消融 |
| 图 3 | 阶段后验、不确定性、预算和动作的 episode 时间线 |
| 图 4 | 成功/失败 case（阶段过早推进、关键 landmark 被压缩） |

### 3.4 算力

约 **¥110–180**（环境 + 主评测；A1 另计 ¥20–40）。临港月约 2 周末：挂机长评测 / 问环境，**到场不改网络结构**。

### 3.5 环境降级

| 档 | 设定 | 何时用 |
|----|------|--------|
| D0 | Uni-NaVid/NaVid + R2R-CE | 默认 |
| D1 | 缩小场景/官方脚本可跑部分 | 全量 Habitat 暂不通 |
| D2 | NoMaD 窗口预算 + 轨迹指标 | 仅保底；叙事变弱，需改包装 |

**门禁**：连续 3–4 周无法出单条 episode 指标 → 启动 D1/D2 决策会，不无限耗在装环境上。

### 3.6 两道方法 Kill Test

**Kill Test 1：Oracle Headroom**

在约 100 个固定 val-seen/calibration episodes 上比较 Original、Fixed-Tight、Normalized-Time 和 Oracle-Stage，且 Avg Tokens 匹配 ±3%。

- **Go**：Oracle 相对 Fixed-Tight 恢复约 1–2pp SR，或多预算点出现稳定更优 Pareto 趋势。
- **Pivot**：Oracle 也无明显收益。停止继续调阶段估计器，转向 relevance、循环恢复或缓存复用。

**Kill Test 2：Stage 是否超越 Time**

比较 M1、Normalized-Time 和 Shuffled Stage。

- **Go**：M1 稳定优于 Time，且 Shuffle 退化。
- **降级**：M1 与 Time 等价，不再把 instruction stage 作为核心创新。

---

## 四、稳健时间线（约 2026.8 – 2027.3）

> 每周 15–20h；第一次写小论文，**写作单独留月**。

| 阶段 | 时间 | 目标 | 验收 |
|------|------|------|------|
| **P0 地基** | 2026.8–9 | 综述/开题；Habitat 或官方推理跑通；token 可日志 | ≥1 ep 出 SR 字段 + token 数 |
| **P1 Headroom** | 2026.10 | Fixed Sweep + Time + Oracle | Kill Test 1 |
| **P2 最小方法** | 2026.11 | A0 + M1 + Shuffle | Kill Test 2 |
| **P3 主表** | 2026.12–2027.1 | M1 主表；有必要再加 M2；冻结超参 | 达到 §0.3 |
| **P4 写作** | 2027.1–2 | 英文初稿 → 改 2 轮（导师/自查） | 可编译 PDF |
| **P5 投稿** | 2027.2–5 | 对准 §六 主投 CFP | 提交回执 |

若公安项目 8 月启动：P0 保开题+环境；P1 可顺延 1 月，**主投仍瞄 2027 春夏档**，不改「稳健」总策略。

---

## 五、第一次写会文：写作与材料包

### 5.1 建议结构（英文 IMRaD）

| 节 | 篇幅直觉 | 第一次写注意 |
|----|----------|--------------|
| Abstract | 150–250 词 | 问题一句 → 方法一句 → 数字两句 → 不说 SOTA |
| Intro | 1–1.5 页 | **3 条 contribution 各对应一表/图** |
| Related | 0.75–1 页 | 记忆效率 / VLN-CE VLA / 进度与纠错 三簇 |
| Method | 1.5–2 页 | 公式少而清；规则表可直接放 |
| Experiments | 2 页 | 设置可复现；失败分析一段 |
| Conclusion | 0.25 页 | 限制 + 未来（可学习门控 / L1） |

### 5.2 投稿前自检

- [ ] 切割句 3 条（Uni-NaVid / StreamVLN 或 Efficient-VLN / AwareVLN）  
- [ ] 表 1 + 消融 + 效率列  
- [ ] 无「全面 SOTA」措辞  
- [ ] 匿名要求（若双盲）按 CFP  
- [ ] 与导师确认作者单位、是否与组内在投工作重叠  

### 5.3 推荐精读（写 Related 前）

P0：NaVid、Uni-NaVid（已有笔记）、**VLN-Cache、NavFoM/BATS**  
P1：StreamVLN、Input-Adaptive Efficient VLN、Progress-Think、AwareVLN  
实现锚点：`学习笔记/Uni-NaVid论文学习总结.md`（τ、三层记忆）  

新增的最近邻核查入口：

- [VLN-Cache](https://arxiv.org/abs/2603.07080)：语义动态感知缓存，是首要切割对象。
- [NavFoM/BATS](https://arxiv.org/html/2509.12129)：固定 token 预算下的近期偏置采样，是 Recency 基线依据。
- [CCF 第七版目录](https://www.ccf.org.cn/Academic_Evaluation/By_category/)：仅 Full/Regular paper 按目录会议认定；WACV 未列入当前目录。

**近月 arXiv 清单（2026-05～07，已用 find-papers 拉取）**：  
→ [`近月VLN文献-202605至202607.md`](../../近月VLN文献-202605至202607.md)  
Intro 固定三刀建议：**AwareVLN** · **SpaceVLN/VLN-AVP** · **FutureNav/Token-Wise Streaming**。

---

## 六、投递方案（会址优先 · S3 Venue）

> **务必核当年 CFP**（截止/页数/双盲会变）。下表基于 2026-07 公开信息，作规划用。  
> **偏好**：中国开会 > 近邻易出行 > 欧美。签证政策因护照与时间而异，出行前自行核验；下表「出行」为相对难度，非法律意见。

### 6.1 会址筛选原则

| 优先级 | 类型 | 例子 | 说明 |
|--------|------|------|------|
| ★★★ | 中国内地 | **PRCV** | 毕业认定友好、出行成本低、适合第一篇 |
| ★★☆ | 近邻亚洲 | **ICIP 2027 新加坡**、MMM（柬埔寨）、ACCV（日本等） | 飞行短；中国普通护照赴新加坡短期免签，日本通常需签 |
| ★☆☆ | 欧美 | IROS 2027（意）、ICIP 2026（芬）等 | 出行成本高；仅在技术或投稿窗口明显更合适时考虑 |

### 6.2 时间现实（以「今天=2026-07-26」计）

| 会议 | CCF | 会址 / 时间 | 截稿（已知/约） | 对本课题 |
|------|-----|-------------|-----------------|----------|
| PRCV 2026 | C | 哈尔滨 · 2026-08 | 已过（约 5 月） | ❌ 赶不上 |
| ACCV 2026 | C | 大阪 · 2026-12 | 已过（约 7-05） | ❌ 赶不上；会址近但需办日本签 |
| ICIP 2026 | C | 坦佩雷（芬兰）· 2026-09 | 通常已过 | ❌ 且欧美，非首选 |
| **MMM 2027** | C | **暹粒（柬埔寨）** · 2027-01 | **2026-08-16** | ⚠️ 仅 3 周，**稳健路线不硬冲**；若已有完整主表可例外 |
| **ICIP 2027** | C | **新加坡** · 2027-11-29～12-03 | 官方仍显示 **Coming soon** | ✅ **亚洲替代候选** |
| **PRCV 2027** | C | **中国（城期待官宣）** | 往年约春末（**待官宣**） | ✅ **国内首选主投** |
| **IROS 2027** | C | **佛罗伦萨（意大利）** · 2027-09-26～10-01 | **2027-03-01** | △ 学术匹配；长途、申根和假期成本高 |
| WACV 2027 | **不默认认定** | 奥兰多（美）· 2027-01 | 通常夏秋（**待核**） | ❌ 第七版 CCF 官方目录未列，不作毕业主路径 |
| ACCV 下一届 | C | 亚洲轮转 | 随 CFP | ✅ 亚洲备投 |

### 6.3 近年中稿率（务必点链接自核）

> 往年快照，**不保证**来年；完整表与更多链接见  
> [`.cursor/skills/academic-research/references/venues.md`](../../../.cursor/skills/academic-research/references/venues.md)。

| 会议届次 | 投稿→录用 | 中稿率 | 核查链接 |
|----------|-----------|--------|----------|
| **PRCV 2024** | 1526→579 | **≈37.9%** | [Springer PRCV 2024 Part II](https://link.springer.com/book/10.1007/978-981-97-8490-5) |
| **PRCV 2023** | 1420→532 | **≈37%** | [Crossmark 元数据示例](https://crossmark.crossref.org/dialog/?doi=10.1007%2F978-981-99-8552-4_16) · [PRCV 2023 站](https://prcv2023.xmu.edu.cn/) |
| **ACCV 2024** | 839→270 | **≈32.2%** | [Springer PDF Part I](https://link.springer.com/content/pdf/10.1007/978-981-96-0885-0.pdf) · [书页](https://link.springer.com/book/10.1007/978-981-96-0885-0) |
| **ACCV 2026** | — | 待公布 | [accv2026.org](https://accv2026.org/) · [Submissions](https://accv2026.org/submissions/) |
| **ICIP 2023** | 1647→732 | **≈45%** | [IEEE TPC Welcome DOI](https://doi.org/10.1109/icip49359.2023.10222530) · [录用列表](https://cmsworkshops.com/ICIP2023/papers/accepted_papers.php) |
| **ICIP 2027** | — | 待核 | [IEEE SPS 官方会议信息](https://signalprocessingsociety.org/events/2027-ieee-international-conference-image-processing-icip)；截稿以 CFP 为准 |
| **MMM 2024** | 297→112 | **≈37.7%** | [Springer MMM 2024 Part I](https://link.springer.com/book/10.1007/978-3-031-53305-1) |
| **MMM 2027** | — | 待公布 | [mmm2027.net](https://mmm2027.net/) |
| **IROS 2025**（C，对照） | 4306→1991 | **≈46.2%** | [CS Conf Stats IROS](https://csconfstats.xoveexu.com/conferences/iros/)（第三方，请再对官方） |
| **IROS 2024**（C） | ~3400→~1600 | **≈47% 量级** | [CS Conf Stats 2024](https://csconfstats.xoveexu.com/conferences/iros/2024/) · [IEEE RAS 报道（提及 3753 submissions）](https://www.ieee-ras.org/2024-iros-36th-edition-of-international-conference-on-intelligent-robots-and-systems-in-middle-east-and-north-africa-region/) |

**读数提醒**：PRCV/ICIP/MMM 往年约 **35–45%**，仍需完整主表+消融；**中稿率高 ≠ 水会**，也不等于个人命中率高。

### 6.4 推荐投递路径（稳健）

```
主路径 A（首选）：实验定稿 2027.1–2 → 投 PRCV 2027（国内，往年~38%）
替代路径 B（亚洲）：放弃 PRCV 后，才可用同稿投 ICIP 2027（新加坡）
备投：     ACCV 下一届（往年~32%）
条件替代： 主表明显强、导师认可且现场报告人确定 → IROS 2027
```

**同稿不得双投**：IROS、PRCV、ICIP 的审稿期可能重叠，不能把它们当作同时在审的并行路径。

| 角色 | Venue | 会址友好 | 往年中稿率量级 | 稿件侧重点 |
|------|-------|----------|----------------|------------|
| **主投 1** | **PRCV 2027** | ★★★ 中国 | ~38% | 视觉方法+应用；英文 LNCS |
| **亚洲替代** | **ICIP 2027** | ★★☆ 新加坡 | ~45%（2023） | 效率/视觉历史压缩 |
| 备投 | ACCV 下一届 | ★★☆ 亚洲 | ~32% | 视觉导航 |
| 排除 | WACV | ★☆☆ 美 | 不作为 CCF-C | 官方目录未列；除非学院另有书面认定 |
| 不优先 | 仅因截止近投欧美 | — | — | 与会址偏好冲突 |

### 6.5 倒推工作日历（示例）

假设主投 **PRCV 2027** 截稿约 **2027-04～05**（往年量级，**以官宣为准**）：

| 节点 | 最迟建议 |
|------|----------|
| 环境跑通 | 2026-09 底 |
| 方法初表 | 2026-12 |
| 主表冻结 | 2027-01 底 |
| 英文初稿 | 2027-02 底 |
| 导师改稿 + 定稿 | 截稿前 3–4 周 |
| 提交 | CFP 截止前 ≥3 天（防系统故障） |

若 ICIP 2027 截稿更早：以 **更早的那个亚洲/国内会** 为倒推锚点。

### 6.6 出行备忘（个人规划用）

- **哈尔滨 PRCV 2026**：会期将至，本稿赶不上开会；以后国内 PRCV 优先报名。  
- **新加坡 ICIP 2027**：近邻枢纽；中国普通护照短期免签，仍需提前确认经费和现场报告安排。  
- **日本 ACCV**：近但通常需签证，录用后再办即可。  
- **柬埔寨 MMM**：近邻、费用相对低；稳健线不因 8 月截稿抢投。  
- **美国 WACV**：第七版 CCF 官方目录未列，且签证与假期成本高，不纳入毕业投稿路径。

---

## 七、风险与应对

| 风险 | 概率 | 应对 |
|------|------|------|
| Habitat/权重耗时过长 | 高 | P0 设 3–4 周门禁 → D1/D2 |
| 第一次英文写作慢 | 高 | P4 单列 4 周；先写 Method/Exp 再写 Intro |
| 启发式阶段噪声 | 中高 | 先做 Oracle Headroom；单调/有限回退约束 |
| VLN-Cache/近期工作重叠 | 高 | 正面切割；总预算匹配、Stage-vs-Time、分阶段保留 |
| 时间调度解释全部收益 | 中 | 将 Time 设为主基线与 Kill Test |
| token 降低但延迟不降 | 中 | 计入估计器开销；降级为 token/memory efficiency |
| 公安项目占时 | 中 | 顺延实验，不改主投「2027 档」 |
| CFP 变动/会址未定 | 中 | 双锚：PRCV + ICIP，谁先就绪投谁 |
| 与组内 HyperDCM 撞车 | 低～中 | 开题时向导师确认切割 |

---

## 八、文献工具状态（find-papers / arXiv）

| 检查时间 | 结果 |
|----------|------|
| 2026-07-26 早 | 曾超时 / 429 |
| 2026-07-26 近午 | **已跑通**；间隔 1–2 分钟单次调用稳定 |
| 产出 | [`近月VLN文献-202605至202607.md`](../../近月VLN文献-202605至202607.md)（去重约 51 篇） |

```bash
export CONTACT_EMAIL=你的邮箱
python3 ~/.cursor/skills/find-papers/scripts/arxiv_search.py \
  --query 'all:"vision-language navigation" AND submittedDate:[202605010000 TO 202607262359]' \
  --max-results 30 --sort submittedDate --json
```

---

## 九、与仓库文档关系

| 文档 | 关系 |
|------|------|
| **本文** | 选题与实验技术路线权威版（v3.1 精华整合） |
| `技术路线/CCF-C论文方向与2027投稿参会规划.md` | 会议、地点、签证、投稿互斥和时间线的最新权威版 |
| `学习笔记/VLN研究方向实施路径.md` §5 | 两年规划中的同题摘要；节奏冲突时 **以本文为准** |
| `.cursor/skills/.../venues.md` | 投递速查（应与 §六 同步） |
| `学习笔记/VLN必看论文清单.md` | A★ IP-Budget |
| Uni-NaVid 学习总结 | Merging 实现锚点 |

---

## 十、本周可执行下一步

1. 固定 Uni-NaVid commit、权重、Habitat/R2R-CE 版本和硬件环境。  
2. 跑通 ≥1 条 episode，先记录 token、policy latency 和 total latency；接入 StageEstimator 后再补 stage、budget 与 estimator latency。  
3. 建立约 100 个固定 val-seen/calibration episode 列表。  
4. 先实现 Fixed Budget Sweep、Normalized-Time 和 Oracle 接口，完成 Kill Test 1。  
5. 精读并写出 Uni-NaVid、VLN-Cache、NavFoM/BATS、Progress-Think、AwareVLN 的切割表。  
6. 与导师确认：Oracle 无 headroom 时允许及时 Pivot，不为保住题目继续堆模块。

---

*文档版本：v3.1 | 2026-07-27 | 外部 v3.0 精华整合 · 控制首篇工作量 · Conditional Go*
