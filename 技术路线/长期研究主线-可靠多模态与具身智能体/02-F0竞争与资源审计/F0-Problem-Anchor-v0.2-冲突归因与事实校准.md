# F0 Problem Anchor v0.5：风险受控的选择性空间事实更新

> 日期：2026-08-16
> 状态：当前 F0 工作锚点；文件名保留 v0.2 以维持已有链接
> v0.5 更新：完成竞争矩阵 10 篇全文审计，并吸收三轮独立方案评审（设计/预注册 READY 9.15；E0 尚未运行）
> 对应长期主线：Paper C「冲突归因与多模态空间事实校准」

## 1. 一句话问题

当语言指令、语义记忆、当前视觉、局部拓扑/几何和身体反馈互相矛盾时，机器人能否判断**冲突来自哪里、哪个区域/哪条任务相关空间事实当前不可信、更新应在多大范围和多久内有效**，并通过有范围的事实校准提高闭环导航可靠性？

## 2. 为什么从 v0.1 调整

v0.1 已把问题收紧到语义—几何冲突，但其方法表述仍以“重观察、回退、恢复”为中心。竞争审计后发现：

- 通用 `continue / intervene` 效用门控与 DIAL 方向接近；
- 主动重观察的视角价值、downstream regret 和 no-look scorer 与学长 Look-to-Decide 的贡献边界接近；
- 单纯检测失败或触发恢复，也容易与 AwareVLN、Navigation Heads 等工作重叠。

因此，当前核心从“**何时恢复**”改为“**冲突来自哪类证据，以及可疑事实应被怎样校准**”。恢复动作只承担验证闭环价值，不承担主要创新。

### 2.1 十篇全文审计后的边界更新

- *The Sword, Shield, and Achilles' Heel* 已证明：文本格式/压缩会改变 LLM 空间推理，显式拓扑较稳定，但错误或重复语义能压过正确结构；
- VLM-GroNav 已实现：用关节力或 wheel/LiDAR odometry 修正 terrain-class traversability，并将更新同时用于 VLM 全局规划和 CLIP/DWA 局部规划，在四足和轮式真机闭环验证；
- ViTA 已实现：用观点多样化训练形成语义分歧置信度、用训练期深度蒸馏预测坡度/高差风险，并在 RGB-only 推理时融合为连续可通行 costmap；
- VLN-NF 已实现：对“目标不在指定房间”的 false-premise 指令进行到达、探索取证和任务级 FOUND/NOT-FOUND，并提出同时约束覆盖、判断和成本的 REV-SPL；
- 因此，“语义会错”“融合语义和物理/几何信号”“在线更新地形代价并重规划”“搜索后判断任务不可行”均不足以单独构成当前贡献；
- CATNAV 已覆盖 VLM 风险缓存、场景新颖性刷新、本体相关 costmap 和真机闭环；OpenNav 已展示 MLLM 看原图可隐式纠正 detector caption；Velociraptor 已覆盖视觉—几何风险、OOD uncertainty 与强真机部署；VoSI 和 DIAL 分别封住“何时看”和“何时额外计算”；
- 当前新增差异必须是：**competing source hypotheses + region-addressed fact + abstention + independently certified false-update risk + scoped/versioned transition**。

完整审计见：[竞争矩阵十篇全文审计](../../../学习笔记/论文精读/00-跨论文沉淀/02-竞争矩阵十篇全文审计-v0.1.md)。

## 3. 最小科学假设

> 在相同冻结感知、规划器、观察和后备预算下，竞争来源假设能够提供单一 uncertainty 所没有的事实写入信息；经独立认证的选择性更新器能在相同 false-update risk 下获得更高的授权覆盖率，并在顺序任务中减少错误传播和 collateral update。

这个假设包含三个必须分别成立的命题：

1. 受控冲突会对冻结导航器造成稳定、可重复的任务伤害；
2. 部署时可观测的多模态证据足以区分 `H_F` 事实当前无效、`H_O` 当前语义观测不可靠、`H_R` 空间—时间配准不可靠；
3. `evidence insufficient` 不作为来源标签，而触发 abstention；
4. 独立 `cal-select/cal-cert` 能把来源后验转化为可审计的错误更新风险控制；
5. region-addressed、versioned update 比 whole/class refresh 更少污染未受影响事实，并能被后续任务复用。

## 4. 第一篇论文的冻结边界

### 4.1 输入

- 当前 RGB 或 RGB-D 观测；
- 局部拓扑、代价地图或几何可达性；
- 语言指令或目标描述；
- 已有语义地标/空间事实；
- 冻结导航策略给出的动作或航点。

### 4.2 第一阶段事实对象与输出

- 最小谓词：`traversable(region_id, embodiment_id, condition)`；Paper C 用它验证一般接口的最小实例，不声称覆盖所有空间事实；
- 来源后验：`q(H_F), q(H_O), q(H_R)`；
- abstention：关联不稳、coverage 不足、后验熵高时不授权更新；
- 事实有效性 `v_i ∈ [0,1]` 与状态 `active / disputed / downweighted`；
- 受影响对象：`region_id / fact_id`，每次更新保存 `version_before/version_after/evidence_ids/rule_version`；
- 有效范围：`task / session`；Paper C 不执行永久 `retired`，自动恢复和长期生命周期留给 Paper B；
- 授权结果：`authorize A^- / abstain`。`A^-` 仅用于风险受控地降低事实有效性，不输出通用恢复效用。

### 4.3 更新粒度

| 粒度 | Paper C 中的定位 |
|---|---|
| Class-level：如所有 `grass` 同时降权 | VLM-GroNav 近邻式强基线 |
| Region-level：如 `region_17` 当前低可通行 | 第一版首选实现 |
| Fact-level：带位置、条件、来源和时间的具体命题 | schema 上限；复杂生命周期留给 Paper B |

### 4.4 分阶段冻结冲突

1. **E0/E1 只做 embodiment-conditioned traversability**：在相同残差强度下构造事实真实失效、当前语义观测不可靠、配准不可靠三类 source-matched counterfactual sessions；
2. **False-landmark 只作为 E1 通过后的迁移测试**：不与第一阶段并行开发；
3. 跨天的地标移动、消失和布局变化属于 Paper B，不进入 Paper C 主实验。

这样收缩是为了先证明一般接口存在 source-attribution headroom，而不是同时解决两个谓词族和实体匹配。

### 4.5 固定下游动作

为了隔离归因与校准的贡献，各方法共享同一条固定后备链路：

1. 将被判定为可疑的语义事实降权或标记为 `disputed`；
2. 交给冻结规划器重新规划；
3. 必要时允许有限步几何接管；
4. 无安全可行动作时停止。

重观察可以作为固定验证动作或外部模块，但不训练通用“是否看/看哪里”的策略。

### 4.6 新增强基线

- **Direct Physical Mapping**：物理信号经阈值、逻辑回归或校准函数直接映射到代价，不经过 VLM/归因器；
- **Same Costmap + Classical Planner**：给 A*/Dijkstra 使用相同更新后的代价图；
- **Binary Conflict Detector**：只判断有无冲突，不区分来源；
- **Class-level / Region-level / Fact-level Update**：隔离更新粒度的价值；
- **Sensor/Alignment Fault Control**：注入定位、时间同步或传感器异常，防止把工程故障误判为环境变化；
- **ViTA-style Reliability Fusion**：语义置信度/分歧 + 几何风险固定融合，不输出来源；
- **VLN-NF-style Task Abstention**：匹配搜索预算后只输出 FOUND/NOT-FOUND，并接固定澄清或扩展搜索；
- **Oracle Source + Oracle Fact**：分别测量来源归因与 observation-to-fact 关联的上限。
- **CATNAV-style Scene Refresh**：场景新颖性触发统一缓存刷新；匹配 VLM 调用预算；
- **OpenNav-style MLLM Re-reasoning**：相同图像/文本/传感器下让 MLLM 统一重推理，不维护显式事实状态；
- **Velociraptor-style Single Risk/OOD Score**：相同视觉—几何输入下输出单一风险或不确定性；
- **Whole/Class Refresh**：测量更新未受影响区域的 collateral damage。

### 4.7 风险受控授权规则

1. `train` 拟合固定的 timestamp-aware DeepSets 来源后验；
2. `cal-select` 搜索 coverage 与 `q(H_F)` 阈值以最大化授权覆盖；
3. `cal-cert` 在规则完全冻结后，只认证这一组阈值；
4. 认证统计单位为独立 session 中唯一的 `fact-update opportunity`，连续帧不能当独立样本；
5. 预注册 `δ=0.05, α=0.05`，用单侧 Clopper–Pearson 上置信界检验 false-update risk；
6. 认证失败后不得在 `cal-cert` 上继续调参，只能重新收集预注册批次或宣布当前规则不可部署。

## 5. 最强反对意见与必须回答的问题

### 反对意见 A：只是换名字的失败检测

必须证明模型不仅预测“要失败了”，还识别冲突来源，并对**具体空间事实**产生可评估的信任更新。

### 反对意见 B：置信度阈值就够了

必须加入仅视觉置信度、仅语义置信度、固定阈值和二元冲突分数基线；若来源归因不改善校准或闭环结果，则不保留复杂模块。

### 反对意见 C：效果来自更频繁的回退

所有方法必须匹配后备动作预算、规划调用次数和延迟；报告同成本结果及误触发率。

### 反对意见 D：冲突标签只在仿真中成立

需要在真实轮式车上复现同一观测词典和两类受控冲突，并明确仿真特权信息只用于标注，不能作为部署输入。

### 反对意见 E：VLM-GroNav 已经完成物理反馈更新

必须证明本方法不是 `terrain class → traversability` 的换名：至少报告来源归因、受影响 `region/fact`、更新范围和有效期；若 class-level 简单更新达到相同结果，则停止细粒度主张。

### 反对意见 F：异常来自传感器或对齐故障

必须显式加入 localization/alignment/sensor fault 对照，并报告 observation-to-fact 关联准确率；否则不能把里程计差、视觉不一致或关节异常直接解释成环境事实变化。

### 反对意见 G：ViTA 式可靠性融合已经够了

必须在相同输入下比较 `不确定性 + 几何风险 → 单一分数` 与显式来源归因；若后者不能改善事实更新正确率或来源条件化恢复，则删除归因主张。

### 反对意见 H：VLN-NF 式 NOT-FOUND 已经解决错误前提

必须证明任务级拒绝不能替代具体事实更新：至少比较 `NOT-FOUND + 固定 fallback` 与 `source + fact + status`，并报告后续任务中的错误传播、恢复和事实复用。

### 反对意见 I：CATNAV 的缓存刷新已经足够

在背景近似不变、局部 region fact 失效的条件下比较 scene refresh 与地址化更新；若同 VLM 预算下 false-update、collateral update 和顺序任务表现等价，停止事实级主张。

### 反对意见 J：OpenNav 统一 MLLM 重推理已经能纠错

相同图像、文本、传感器和调用预算下正式比较；若即时重推理在错误写入和后续任务传播上等价，显式事实状态没有独立价值。

### 反对意见 K：这是 selective classification 的直接应用

必须证明 source posterior 在相同 false-update risk 下比单一 uncertainty 获得更高授权 coverage，并把增益转化为顺序任务中的较低错误传播与 collateral damage；只提高 source macro-F1 不足以支持贡献。

## 6. 最小实验链

| 阶段 | 要回答的问题 | Go 条件 | Stop / 重构条件 |
|---|---|---|---|
| F0a 竞争审计 | 最近邻是否已覆盖同一对象、输入、输出和闭环证据？ | 能写出至少一个机制差异和一个证据差异 | 只剩特征替换或命名差异 |
| F0b 资源审计 | Habitat、Isaac Sim、真车能否记录共同证据？ | 时间同步、传感器、动作、事实 ID 可落盘 | 无法构造一致的数据契约 |
| E0 基线 | 冻结导航器能否稳定复现？ | 无扰动方差可控 | 基线本身不稳定 |
| E1 更新正确性 | 来源假设能否提高安全写入覆盖率？ | 在目标 `δ` 下 coverage 优于单一风险/二元检测，认证通过 | Oracle source 无 headroom，或 `cal-cert` 失败 |
| E2 顺序闭环 | region update 能否被后续不同任务复用？ | 降低错误传播、错误写入和 collateral update | MLLM 重推理、scene/class refresh 等价 |
| E3 真车复现 | 最关键趋势能否复现？ | 真实失效与伪冲突的误更新趋势一致 | 依赖仿真特权或真车不可观测量 |

## 7. 必须报告的指标

- 任务：SR、SPL/路径效率、goal distance；
- 安全：碰撞、不可行动作、紧急停止；
- 归因：macro-F1、混淆矩阵、AUROC/AUPRC；
- 校准：ECE、Brier score、事实状态准确率；
- 更新：observation-to-fact 关联准确率、错误传播率、class/region/fact 分层结果；
- 证据：authorized update coverage、false-update risk、selective risk–coverage curve、过早更新率；
- 范围：collateral update，即未被目标证据指向却被刷新/类别传播改变的区域事实比例；
- 闭环：冲突恢复率、误触发率、平均后备动作次数；
- 部署：端到端延迟、额外显存/内存、真车频率；
- 统计：多随机种子或多任务重复、置信区间、按冲突类型分层结果。

## 8. 暂不授权的内容

- 不开发通用反事实干预效用估计器；
- 不把 Look-to-Decide 的视角价值标签或 scorer 默认为本论文贡献；
- 不在 Paper C 中开发跨会话持续学习或大规模世界模型；
- 不用额外 LLM 调用次数替代可解释、可部署的归因证据；
- F0、F1 未通过前，不开启大规模训练。

## 9. 下一步唯一优先事项

竞争矩阵已经完成。现在只做 E0，不先扩展网络：

1. 确定性 association 的 coverage/accuracy；
2. 单一 risk baseline 的 false-update curve；
3. Oracle source 在相同风险下的最大授权 coverage；
4. 判断来源归因是否存在可利用 headroom。

若 Oracle source 相对单一 risk 没有明显 coverage headroom，立即停止来源竞争方案；有 headroom 后，才实现 DeepSets 与 `cal-select/cal-cert`。
