# Look-to-Decide 组会汇报与一日验证方案 v1.0

**中文题目**：Look-to-Decide：基于反事实决策翻转监督的语义-几何主动导航  
**英文题目（当前版）**：Look-to-Decide: Counterfactual Decision-Flip Active Perception for Semantic-Geometric Navigation  
**更稳妥的论文题目建议**：Look-to-Decide: Counterfactual Replanning for Decision-Impact Active Perception in Semantic-Geometric Navigation  
**目标会议**：ICRA 2027  
**版本日期**：2026-07-31  
**用途**：组会汇报、相关工作精读、一天可行性验证和后续方案冻结

> 证据边界：截至 2026-07-31 的检索没有发现与“同状态视角干预 + 下游导航重规划 + 有益决策翻转监督 + 语义几何导航”完全相同的论文。但主动感知、Value of Information、任务相关视角选择、反事实导航监督均有充分先例，因此不能声称“首次任务驱动主动感知”或“首次反事实导航”。

## 0. 结论先行

这个 idea 值得做，但需要把核心从“decision flip”进一步收紧为：

> **beneficial decision impact：新观察不仅改变导航决策，而且在隐藏真值下减少决策 regret；如果没有足够收益，机器人应当不看、直接行动。**

单纯的二值 decision flip 不够，因为噪声、规划器不稳定或两个近似等价轨迹之间的切换也会导致 flip。论文真正需要学习的是“哪一个视角会提供足以改善下游决策的信息”，decision flip 只是可解释的中间事件。

一天 PoC 不训练完整主动感知网络。第一天只验证两个问题：

1. 在有遮挡和语义歧义的状态中，是否存在少量视角能显著改变并改善导航决策？
2. 这些视角是否与最大熵、最大未知区域或最大几何信息增益选择不同？

若这两个问题不能得到肯定答案，就不应进入大规模数据生成和模型训练。

---

## 1. 组会汇报版本

### Slide 1：题目与一句话方案

**一句话方案**

传统主动感知选择“看见最多”的视角；Look-to-Decide 选择“最可能改变并改善当前导航决策”的视角。训练时，在同一隐藏世界状态下渲染多个候选视角，分别更新语义-几何 belief 并重新规划，以“是否产生有益决策翻转及减少多少 oracle regret”作为监督；部署时只执行一个预测价值最高的 look action，或直接选择 no-look。

**一句话问题**

> 机器人不需要看得更多，而需要知道：还有哪一眼，可能让我改变当前决定？

### Slide 2：实际问题与失败案例

考虑 Scout Mini 到达 T 字路口：

- 当前前视 RGB-D 只看到左右两个局部通道。
- 几何上两条路都可通行，当前规划器选择更短的左路。
- 左侧遮挡后存在横置障碍，右侧墙面上有与目标有关的语义标志。
- 向左看可以发现障碍并切换到右路。
- 向右后方看虽然能减少大量地图熵，但不影响任何候选路线。

现有方法常用 entropy、unknown coverage、semantic similarity 或 localization confidence 评价视角。这些指标衡量“获得了多少信息”，不直接回答“这些信息是否会改变下游决策”。

### Slide 3：Research Question

**主 RQ**

在冻结导航规划器、候选轨迹集和 belief 更新模块后，利用同状态候选视角干预产生的 decision-impact supervision，能否比通用信息增益和任务相关视角基线更准确地选择会改善导航决策的视角，并在有限感知预算下提高安全成功率和路径效率？

**假设**

- H1 标签存在性：模糊状态中存在稀疏但稳定的 beneficial decision-impact views。
- H2 区分性：beneficial views 与 entropy/unknown coverage 的 top-1 视角不完全重合。
- H3 可学习性：仅凭当前 belief、候选轨迹和候选视锥信息，可以预测 beneficial view。
- H4 闭环有效性：学习式 Look-to-Decide 在相同 look budget 下减少 oracle regret，并改善 SSR/SPL。

### Slide 4：核心概念

1. **Belief \(B_t\)**：机器人根据历史观测维护的局部语义-几何地图，包括 occupancy、semantic embedding/class probability、unknown mask、置信度和信息时效。
2. **Motion decision \(d_t\)**：冻结规划器在 \(B_t\) 上选出的轨迹、局部目标或拓扑路线类别。
3. **View action \(v\)**：固定位置的相机 yaw/pitch，或固定相机机器人执行的低速原地转向。每个 view action 有时间、能量和运动风险成本。
4. **Counterfactual replanning**：在仿真中保存同一隐藏世界状态，分别执行不同 view intervention，获取观测、更新 belief 并重新规划。
5. **Beneficial decision flip**：新视角使决策产生实质变化，并且新决策在完整隐藏真值下的效用更高。

### Slide 5：形式化

冻结规划器 \(P\)，当前决策为：

```text
d0 = P(Bt, goal)
```

对候选视角 \(v\)：

```text
ov = Render(M*, pose, v)
Bv = Update(Bt, ov)
dv = P(Bv, goal)
```

其中 \(M^*\) 是仿真器中的完整世界真值，只用于产生训练标签和评估。

**决策距离**

连续轨迹不能用“坐标略有变化”定义 flip。优先使用路线同伦类别、候选 ID 或第一个局部目标类别：

```text
flip(v) = 1[route_class(dv) != route_class(d0)]
```

若只能使用连续轨迹，则同时要求航向差、轨迹 Hausdorff 距离或路径分叉距离超过阈值。

**oracle regret reduction**

```text
deltaR(v) = OracleCost(d0; M*) - OracleCost(dv; M*)
```

OracleCost 可以由路径长度、碰撞、不可通行语义区域、最小净空和到达失败组成。

**最终正标签**

```text
y_goodflip(v) = 1[flip(v)=1 and deltaR(v) > epsilon]
```

**连续视角价值**

```text
DI(v) = max(0, deltaR(v)) - lambda_view * ViewCost(v)
```

论文应以 \(DI(v)\) 或 regret reduction 为主，binary flip 为辅助解释和分类头。

### Slide 6：为什么不是普通 Information Gain

Information Gain 关心：

```text
观察后，世界状态不确定性减少了多少？
```

Look-to-Decide 关心：

```text
观察后，当前候选决策的排序是否发生有益变化？
```

二者只有在“所有未知区域都与当前决策相关”时才等价。实际导航中，大部分新增信息位于当前候选路径之外，或者不会跨越规划器的决策边界。

ICLR 2025 的 *The Value of Sensory Information to a Robot* 发现，许多机器人任务中的传感信息只在少数时刻真正 task-critical。Look-to-Decide 将这一时间维度问题扩展为“在当前时刻，空间上应该看哪里”。

### Slide 7：系统架构

```mermaid
flowchart LR
    O["RGB-D / LiDAR / Pose"] --> M["Semantic-Geometric Belief"]
    M --> P["Frozen Base Planner"]
    P --> C["Motion Candidates + Costs + Margin"]
    M --> V["Candidate View Frustums"]
    C --> S["Decision-Impact View Scorer"]
    V --> S
    S --> G{"Look value > cost?"}
    G -->|No| E["Execute current motion"]
    G -->|Yes| L["Execute one look action"]
    L --> U["Update belief"]
    U --> P
```

**模块边界**

- Semantic encoder：SAM/Mask2Former/CLIP 或现有开放词汇编码器，不作为主创新。
- Geometric mapper：RGB-D 或 LiDAR 投影为局部 occupancy/height/visibility map，不作为主创新。
- Base planner：冻结，可为 A*/Nav2/MPPI、Dual-BEV 类 planner 或 learned candidate policy。
- Decision-impact scorer：论文主模型。
- Look-or-act gate：避免每一步都转头，体现感知成本。

### Slide 8：Decision-Impact Scorer 输入输出

**输入**

- 局部 occupancy/free/unknown map。
- semantic feature grid、类别概率或 goal relevance map。
- 每个候选轨迹的 rasterized path mask。
- 候选代价、top-2 margin、规划器不确定性。
- 候选视角 frustum/visibility mask、相对 yaw/pitch 和执行成本。
- 当前速度、机器人朝向和目标方向。

**推荐轻量架构**

1. Map encoder：小型 CNN 或 BEV Transformer。
2. Planner encoder：对 K 条轨迹及其 cost/margin 编码。
3. View token：编码视锥覆盖区域、角度和成本。
4. Cross-attention：view token 查询“该视锥与候选轨迹竞争区域的重叠”。
5. 三个输出头：
   - \(p_{flip}\)：发生实质决策翻转的概率。
   - \(p_{good|flip}\)：翻转后改善 oracle utility 的概率。
   - \(\widehat{\Delta R}\)：预期 regret reduction。

**选择规则**

```text
score(v) = p_flip(v) * p_good_given_flip(v) * relu(deltaR_hat(v))
           - lambda_view * ViewCost(v)
```

若所有视角 score 均小于 0，则执行 no-look。

### Slide 9：训练数据如何生成

对每个训练状态：

1. 保存完整仿真状态、传感历史、当前 belief 和 planner 输出。
2. 固定 planner、地图更新规则、随机种子和目标。
3. 记录当前决策 \(d_0\)。
4. 对每个候选视角 \(v_i\) 恢复相同状态，只改变相机朝向或 view action。
5. 渲染新观测，更新 belief，重新规划得到 \(d_i\)。
6. 用完整仿真真值评估 \(d_0\) 和 \(d_i\)。
7. 生成 flip、good-flip、regret reduction 和 view cost 标签。

这里的“counterfactual”只指仿真中的受控视角 intervention。除非能证明 reset、动态物体状态、传感噪声和规划器随机性可重复，否则应使用更保守的 **branched viewpoint intervention** 表述。

### Slide 10：训练目标

```text
L = L_goodflip_BCE
  + alpha * L_deltaR_Huber
  + beta  * L_view_ranking
  + gamma * L_calibration
```

- BCE 解决正负视角分类。
- Huber 预测连续 regret reduction。
- Ranking loss 强制同一状态内 beneficial view 高于 entropy-only 或无关 view。
- Calibration 保证 look-or-act gate 的阈值可以解释。

由于正标签可能稀疏，训练/测试必须按 scene 和布局实例切分，不能把同一状态的多个视角随机分到不同 split。

### Slide 11：候选创新点

**C1：Counterfactual replanning supervision**

通过同一隐藏世界状态下的候选视角干预，利用下游规划器的有益决策变化产生视角监督，而不是用地图熵或人工 gaze label。

**C2：Planner-conditioned semantic-geometric view valuation**

视角价值同时依赖语义、几何、候选轨迹竞争关系和 planner margin；同一个视角对不同目标、候选集合和车辆状态具有不同价值。

**C3：Decision-sparse active navigation**

联合学习“看哪里”和“是否需要看”，在 sensing cost 下仅在 decision-critical states 触发主动感知。

**条件性 C4：Planner transfer**

若同一 scorer 或同一标签机制可迁移到第二类规划器，则可主张 decision-impact supervision 是 planner-compatible，而非特定系统规则。

### Slide 12：明确不做的主张

- 不声称首次提出 active perception、next-best-view 或 Value of Information。
- 不声称 decision flip 本身等价于因果效应。
- 不把信息熵、CLIP 相似度、camera pan 或语义几何融合单独包装为创新。
- 不在首版中微调 Qwen-VL 作为低层视角控制器。
- 不同时加入 world model 图像生成、CoT、主动建图和多机器人协同。
- 不把仿真中可重复的视角 intervention 外推为真实世界的一般因果识别。

### Slide 13：实验主线

**任务**

在部分可观测的室内外语义导航场景中，机器人需要在路线分叉前决定是否执行一个 look action，并随后选择局部路线。

**场景轴**

- 几何遮挡：隐藏障碍、窄通道、负障碍或高低障碍。
- 语义歧义：目标类别线索、门牌/区域标志、可通行材质或禁止区域。
- 相关性对照：高熵但与候选路径无关的区域。
- 视角成本：原地 yaw、云台 pan 或短距离侧移。

**核心基线**

1. No-look：直接执行当前 planner 决策。
2. Fixed sweep：固定左右扫描。
3. Random view。
4. Geometry information gain：未知 occupancy/visibility 最大。
5. Semantic entropy/task relevance：语义不确定性或 goal similarity 最大。
6. Planner uncertainty：top-2 cost margin 最小时触发，但按固定方向看。
7. Oracle decision impact：使用仿真真值的上界。
8. Look-to-Decide learned scorer。

**指标**

- 主指标：Safe Success Rate 或 Success Rate。
- 决策指标：oracle regret、correct-route rate、harmful-flip rate。
- 感知指标：beneficial-view precision@1、NDCG、AUPRC、ECE。
- 效率指标：SPL、额外旋转角、look 次数、感知延迟和能耗代理。
- 机制指标：与 entropy baseline 的 top-1 agreement、planner margin 分层表现。

### Slide 14：最强 reviewer 质疑

**质疑 1：这只是 Value of Information 的近似。**  
回应：承认 decision-theoretic VoI 是理论先例。方法贡献应限定为可扩展的 counterfactual replanning label generator、planner-conditioned scorer 和语义几何导航验证，而非重新发明 VoI。

**质疑 2：decision flip 奖励不稳定规划器。**  
回应：只把 utility-positive、超过决策距离阈值且对扰动稳定的 flip 作为正样本；主回归目标是 regret reduction。

**质疑 3：主动看一眼的成本可能高于收益。**  
回应：显式建模 ViewCost，并保留 no-look action；比较每次成功所需 look 次数和额外路径/时间。

**质疑 4：为什么不直接训练更强的全景感知模型？**  
回应：论文问题是有限 FoV、算力和时延预算下的任务关键感知。全景/多相机可作为上界，但不是所有平台都可用。

**质疑 5：只对一个 planner 有效，仍是系统技巧。**  
回应：最终至少在一个确定性 semantic-geometric planner 和一个 learned candidate planner 上验证标签机制或 scorer transfer。

### Slide 15：组会需要确认的决策

1. 主任务采用 Object/Image/Language Goal 中哪一种？建议第一版采用语义目标 + 局部路线选择，避免语言模型成为主变量。
2. 真机的 look action 使用云台还是 Scout Mini 原地 yaw？没有云台时必须把转向纳入 ViewCost。
3. 几何感知来自 RGB-D 还是 2D LiDAR？若使用 360 度 2D LiDAR，主动相机主要改善语义和非平面几何，不能制造几何盲区。
4. 最终是否能接入第二个 planner 做迁移验证？

---

## 2. 相关工作与下午阅读清单

### 2.1 第一优先级：必须精读

| 工作 | WHY / HOW / WHAT | 与 Look-to-Decide 的关系 | 阅读时重点回答 |
|---|---|---|---|
| [The Value of Sensory Information to a Robot, ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/e1126028d9f1f69c13571ec462084d31-Abstract-Conference.html) | 通过 withholding observations 后的性能 regret 研究何时传感具有任务价值，发现 task-critical sensing 往往稀疏。 | 最接近概念基础；它主要研究何时感知，不直接选择空间视角，也不针对语义几何导航。 | 它如何定义 sensory value？能否把其 regret 定义改造成 viewpoint label？ |
| [SPIN: Simultaneous Perception, Interaction and Navigation, CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/html/Uppal_SPIN_Simultaneous_Perception_Interaction_and_Navigation_CVPR_2024_paper.html) | 通过 RL 和 teacher-student 学习移动、操作及主动相机控制。 | 证明联合主动视觉和运动可行；但 active gaze 隐式存在于策略奖励中，没有显式 decision-impact supervision。 | 它如何定义相机动作与奖励？主动视觉消融是否真正隔离？ |
| [ActLoc: Learning to Localize on the Move via Active Viewpoint Selection, CoRL 2025](https://proceedings.mlr.press/v305/li25b.html) | 预测不同 yaw/pitch 的定位精度，并将视角价值接入路径规划。 | 最接近“学习式视角评分 + 模块化 planner”；优化目标是 localization accuracy，而不是下游决策变化。 | 输入如何表示 view direction？如何做单视角和整轨迹评价？ |
| [ImagineNav, ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/eb261df4322a8bd0a73093c4d8a0d02d-Abstract-Conference.html) | 想象候选 future views，让 VLM 选择有价值视角，再用 point-goal policy 到达。 | 与 best-view selection 和 semantic-geometric reasoning 接近；其视角来自人类习惯蒸馏/VLM 偏好，不由 downstream decision flip 监督。 | Where2Imagine 的监督从何而来？是否评价了视角对实际决策的边际贡献？ |

### 2.2 第二优先级：建立新颖性边界

| 工作 | 主要内容 | 必须区分的点 |
|---|---|---|
| [CREStE, RSS 2025](https://www.roboticsproceedings.org/rss21/p136.html) | VFM BEV 表征 + counterfactual IRL，用反事实轨迹示范学习导航 cost。 | 它的 counterfactual 是轨迹/示范层面，不是候选视角对当前决策的影响。 |
| [VISTA, 2025](https://arxiv.org/abs/2507.01125) | 开放词汇任务相关探索，以语义覆盖和视角多样性改善 3DGS 地图。 | 任务相关不等于决策相关；它仍优化 map/coverage proxy。 |
| [ForesightNav, CVPRW 2025](https://openaccess.thecvf.com/content/CVPR2025W/OpenSUN3D/html/Shah_ForesightNav_Learning_Scene_Imagination_for_Efficient_Exploration_CVPRW_2025_paper.html) | 从部分 GeoSem Map 想象完整场景并选长期探索目标。 | 重点是未观测区域想象和探索，不是实际新观测造成的重规划差异。 |
| [Active Perception Meets Rule-Guided RL, ICCV 2025](https://openaccess.thecvf.com/content/ICCV2025/html/Qin_Active_Perception_Meets_Rule-Guided_RL_A_Two-Phase_Approach_for_Precise_ICCV_2025_paper.html) | ObjectNav 探索 + 最后一米主动目标感知。 | Active perception 用于目标定位/停止位姿，不以全局或局部路线 decision impact 监督。 |
| [Action-Aware Pro-Active Safe Exploration, 2025](https://arxiv.org/abs/2503.09515) | 最大化信息效用/导航成本，并主动重规划。 | 已经考虑 action cost，但信息效用仍以 frontier/occupancy 为主。 |
| [SemGeoNav, 2026](https://arxiv.org/abs/2606.16400) | 高层语义推理与局部几何规划结合。 | 可作为 base semantic-geometric planner 参考；没有主动选择下一视角。 |

### 2.3 补充阅读

- [Active Open-Vocabulary Recognition, CVPR 2024](https://openaccess.thecvf.com/content/CVPR2024/html/Fan_Active_Open-Vocabulary_Recognition_Let_Intelligent_Moving_Mitigate_CLIP_Limitations_CVPR_2024_paper.html)：理解视角和遮挡如何影响 CLIP/open-vocabulary perception。
- [Planning By Active Sensing, 2024](https://proceedings.mlr.press/v226/lakshminarasimhan24a.html)：理解视觉采样如何服务路径规划，但该工作属于 workshop。
- [S-Nav: Semantic-Geometric Planning for Mobile Robots](https://arxiv.org/abs/2307.01613)：理解结构化语义几何规划器。
- [Active SLAM Survey](https://arxiv.org/abs/2207.00254)：补足 next-best-view、information gain 和 action cost 的经典定义。

### 2.4 下午阅读顺序

建议总时长 4.5 至 5 小时：

1. **45 分钟**：The Value of Sensory Information，精读 Introduction、方法中的 regret 定义、主要结论。
2. **45 分钟**：ActLoc，精读视角标签、输入表示、规划器接口和泛化实验。
3. **50 分钟**：SPIN，精读 camera action、reward、teacher-student 和 active vision ablation。
4. **45 分钟**：ImagineNav，精读 Where2Imagine 与 best-view 选择。
5. **35 分钟**：CREStE，重点区分 counterfactual trajectory guidance。
6. **30 分钟**：VISTA/ForesightNav 二选一，理解 task relevance 与 map information proxy。
7. **30 分钟**：SemGeoNav，确定未来 base planner 接口。
8. **20 分钟**：写一页 closest-work matrix，不做长篇摘要。

每篇只回答六个问题：

1. 它选择的是“何时看、看哪里、移动到哪里”中的哪一个？
2. 视角价值的监督或奖励是什么？
3. 价值是否直接由 downstream decision/performance 定义？
4. 是否有 no-look/感知成本？
5. 是否使用语义和几何两类信息？
6. 与 Look-to-Decide 的最小不可替代差异是什么？

---

## 3. 一天内验证 idea 是否 work

### 3.1 当天只验证什么

**不验证**

- 不验证完整神经网络能否泛化。
- 不训练 Qwen-VL、VLM 或大型 world model。
- 不接真机闭环。
- 不比较所有 SOTA。

**只验证**

> 在相同隐藏世界状态下，candidate views 是否产生稀疏、稳定、可区分于 information gain 的 beneficial decision impact，并且 oracle 选择该视角后能改善路线决策。

### 3.2 最小实验环境

优先使用已经可运行的 Isaac Sim；若相机/状态 reset 当天无法完成，则退化到 Python 2D ray-casting gridworld，但不能把 gridworld 结果当作论文证据。

**机器人和传感器**

- 差速 UGV。
- 有限 FoV RGB-D，相机水平 FoV 建议 70 至 90 度。
- 候选 view yaw：\(-90,-45,0,45,90\) 度。
- 当天使用 camera pan intervention；不要先模拟整车旋转动力学。

**规划器**

- 确定性 A* 或 Dijkstra。
- 输入为部分语义-几何 costmap。
- 输出左/直/右路线类别及路径 cost。
- 同一 belief 与 goal 必须得到相同决策。

**场景**

建立 3 类共 36 个 ambiguity states，另加 12 个 easy controls：

1. 几何遮挡：左/右候选路线之一在侧视角可见隐藏障碍。
2. 语义歧义：两条几何可行路线中，只有一个视角能看到目标或禁行/区域语义。
3. 无关高熵：某视角能看到大量未知区域，但这些区域不与候选路线相交。
4. Easy controls：当前前视已经足以做出正确决定，合理策略应 no-look。

共计 48 states × 5 views = 240 个候选视角样本，规模足以完成 oracle-level sanity check。

### 3.3 当天实现步骤

对每个 state：

```python
snapshot = save_world_state()
belief_0 = build_partial_belief(front_view)
decision_0 = planner(belief_0, goal)

for view in [-90, -45, 0, 45, 90]:
    restore_world_state(snapshot)
    obs_v = render_view(view)
    belief_v = update_belief(belief_0, obs_v)
    decision_v = planner(belief_v, goal)

    changed = route_class(decision_v) != route_class(decision_0)
    delta_regret = oracle_cost(decision_0) - oracle_cost(decision_v)
    good_flip = changed and delta_regret > epsilon

    log(state_id, view, changed, delta_regret, good_flip,
        geometric_ig, semantic_entropy_drop, unknown_coverage,
        view_cost, planner_margin)
```

**当天的 oracle_cost**

```text
OracleCost(path) =
    path_length
  + 20 * collision_or_blocked
  + 10 * wrong_semantic_region
  + 5  * goal_not_reached
```

权重只用于 PoC，并在正式实验前根据任务定义冻结。

### 3.4 当天比较方法

1. No-look。
2. Random view，固定 20 个随机种子。
3. Max geometric IG：视锥中新观察到的 unknown/free/occupied cells 最大。
4. Max semantic entropy reduction。
5. Max task relevance：目标语义相似度最高的区域。
6. Oracle Look-to-Decide：真实 \(DI(v)\) 最大。
7. 可选轻量学习：用 24 个 states 训练 logistic regression/2-layer MLP，在按场景隔离的 12 个 ambiguity states 上测试；easy controls 单独测试 no-look。

轻量模型的特征先不用图像：

- view frustum 与候选路径 mask 的交集。
- frustum 内 unknown 数量。
- frustum 内 semantic entropy。
- frustum 到 top-2 候选分叉区的距离。
- planner top-2 margin。
- view yaw 和 view cost。

该模型只用于验证标签是否可预测，不代表最终 architecture。

### 3.5 当天指标

**标签诊断**

- Positive-view prevalence。
- 每个 state 是否至少存在一个 beneficial view。
- 同一 state 内 \(DI(v)\) 的动态范围。
- tiny perturbation 后 good-flip 一致率。

**视角选择**

- Beneficial precision@1。
- Oracle regret reduction。
- Correct-route rate。
- Harmful-flip rate。
- 与 max-IG 视角的 top-1 agreement。

**no-look**

- easy controls 上的 unnecessary-look rate。
- ambiguity states 上的 missed-look rate。

### 3.6 Go / Conditional Go / No-Go

**GO**

同时满足：

1. 至少 50% ambiguity states 存在一个 beneficial view。
2. Oracle Look-to-Decide 相比 no-look 的 correct-route rate 提升至少 15 个百分点。
3. 相比最强 information-gain baseline 提升至少 8 个百分点或 oracle regret 降低至少 20%。
4. Max-IG 与 Oracle-DI 的 top-1 agreement 不高于 70%，说明监督信号并非 information gain 的重命名。
5. beneficial label 在轻微纹理、传感噪声或起始位姿扰动下的一致率至少 80%。
6. easy controls 中，加入 no-look gate 后至少 70% 不需要额外观察。

**CONDITIONAL GO**

- oracle 上限明显，但 binary flip 不稳定：保留 continuous regret reduction，删除 decision-flip 主标题。
- 标签存在但过度稀疏：改成 pairwise view ranking 或 top-k beneficial region prediction。
- 几何 IG 已经解决大部分案例，但语义歧义仍有独立收益：把论文范围收缩为 decision-impact semantic sensing。

**NO-GO**

出现任一项：

1. 少于 20% ambiguity states 存在 beneficial view。
2. Oracle-DI 相比 no-look 提升不足 8 个百分点。
3. 信息增益与 Oracle-DI 在 90% 以上状态选择相同视角且闭环结果无差异。
4. 微小噪声导致 harmful flip 超过 15%，表明主要学到 planner instability。
5. 当前 360 度传感器已提供全部决策相关信息，主动视觉没有可观测性缺口。

### 3.7 一天时间表

| 时间 | 任务 | 交付物 | 停止条件 |
|---|---|---|---|
| 08:30-09:15 | 冻结 RQ、route class、oracle cost、5 个 view actions | `poc_spec.md` | 不能清楚定义 beneficial flip 时暂停 |
| 09:15-11:00 | 实现 snapshot/restore、相机 yaw 渲染、partial belief 更新 | 1 个 state × 5 views 日志 | 同状态无法重复则转 2D PoC |
| 11:00-12:30 | 完成 3 个模板场景并验证 planner 决策 | 15 个人工检查样本 | planner 输出不确定则先固定 planner |
| 13:30-15:00 | 批量生成 36 ambiguity + 12 easy states | `view_branch_log.csv` | candidate id/view id 对不上立即停止 |
| 15:00-16:15 | 计算 good-flip、delta regret、IG/entropy baselines | `oracle_analysis.ipynb` | 正标签小于 10% 时先检查场景设计 |
| 16:15-17:15 | 可选 logistic/MLP sanity check | held-out AUPRC、precision@1 | 不做超参数搜索 |
| 17:15-18:30 | 运行 baseline 对照与扰动稳定性 | 主结果表、4 个案例图 | 不根据结果修改阈值 |
| 19:30-20:30 | Go/No-Go 复盘 | 一页 decision memo | 必须记录反例和失败状态 |

### 3.8 当天必须输出的五个结果

1. 一张 5-view 对照图：每个视角的观测、IG、decision、delta regret。
2. 一张散点图：information gain 与 decision impact 的关系。
3. 一张表：No-look、Random、Max-IG、Max-Entropy、Oracle-DI 的 correct-route rate 和 regret。
4. 一张混淆矩阵：轻量 scorer 是否能预测 good-flip。
5. 一个 Go/Conditional Go/No-Go 决策，不允许用“再多做一点看看”替代。

---

## 4. PoC 通过后的最小论文路线

1. 将 oracle label generator 扩展到 3D semantic-geometric belief。
2. 用 5 至 9 个 view actions 生成大规模 branched viewpoint 数据。
3. 训练轻量 Decision-Impact Scorer，不微调 base planner。
4. 在至少三类 ambiguity 和 easy/no-look controls 上评估。
5. 与信息增益、语义相关性、planner uncertainty 和 RL active perception 比较。
6. 在第二个 planner 上验证标签机制或 scorer transfer。
7. 真机先做“原地看一次后再走”的低速协议，再扩展为边走边看。

## 5. 当前新颖性判断

**暂定结论：有条件的新颖性较强。**

最有价值的差异不是 active camera，也不是 semantic-geometric map，而是：

> 用同状态视角 intervention 后的 downstream replanning 和 oracle regret reduction，直接生成“哪些观察值得获取”的监督。

但该差异必须通过下面的实验事实成立：

- decision-impact 与 entropy/coverage 确实不等价；
- beneficial views 足够稀疏且稳定；
- no-look gate 能减少不必要感知；
- 同一机制不依赖单一 planner；
- 改善来自更好的决策，而不是更多传感器输入或更慢的策略。

若一天 PoC 的 Oracle-DI 上限不明显，应在投入 A100/5090 大规模训练前停止这一方向。

## 6. AI 辅助与检索说明

本报告使用 ARS-Codex 辅助完成研究问题收紧、相关工作检索、方法结构化和实验风险检查。论文题名、方法细节、数值结果和引用元数据在进入正式论文前需要由研究者精读原文并从论文首页、会议 proceedings、DOI/Crossref 或出版社页面复核。
