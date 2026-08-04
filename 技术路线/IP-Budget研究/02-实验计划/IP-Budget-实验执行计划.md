# IP-Budget 实验执行计划

> **版本**：2026-08-01 · v1.0  
> **状态**：P0 基础环境与离线样例完成；等待 MP3D 后执行 VLN-CE 闭环  
> **上位路线**：[`IP-Budget-指令进度感知自适应历史预算.md`](../01-技术路线/IP-Budget-指令进度感知自适应历史预算.md)  
> **执行台账**：[`IP-Budget-实验追踪表.md`](../04-实验记录/IP-Budget-实验追踪表.md)  
> **当前硬件**：单卡 NVIDIA L40 48GB；CUDA 11.8 开发镜像；免费数据盘 50GB  
> **首要目标**：先正确复现 Uni-NaVid VLN-CE 基线，再判断阶段感知预算是否存在 Oracle Headroom。

---

## 1. 论文主张与证据边界

### 1.1 主张图

| ID | 待验证主张 | 最低可信证据 | 对应实验块 |
|----|------------|--------------|------------|
| C1 | 在匹配平均视觉 token 预算时，指令阶段信号可获得优于固定预算与归一化时间调度的导航—效率权衡 | Oracle-Stage 在相同 episode、相同硬件、Avg Tokens 差异 ±3% 下，优于 Fixed-Tight/Normalized-Time；至少恢复约 1–2pp SR，或多个预算点呈稳定 Pareto 优势 | E2、E3 |
| C2 | 可部署的轻量阶段预算 M1 能保留主要 Oracle 收益，且收益来自正确阶段语义而非预算波动 | M1 优于同预算 Time；Shuffled Stage 退化；完整计入估计器延迟 | E4、E5 |

### 1.2 必须排除的替代解释

- 收益只是因为方法使用了更多平均 token。
- 收益只是普通的“越往后预算越小”的时间调度。
- 收益只是动态切换预算或近期偏置造成的，与指令阶段无关。
- token 减少但真实延迟没有下降，却被包装成推理加速。
- 在 `val-unseen` 上反复调参导致数据泄漏。

### 1.3 当前不主张

- 不声称全面超越所有 VLN 方法或达到 SOTA。
- 不声称首次提出语义缓存或动态视觉 token 压缩。
- 不承诺24GB显存一定可运行；先在 L40 上测量后再决定是否迁移4090。
- Oracle 阶段是上限诊断工具，不是部署方法，也不直接向策略泄露正确动作。

---

## 2. 实验总流程

```text
P0 环境与官方基线
  -> P0-A 单 Episode 冒烟
  -> P0-B 5 Episode 稳定性与显存测量
  -> E1 固定预算扫描
  -> E2 Normalized-Time 对照
  -> E3 Oracle Headroom（Kill Test 1）
      -> 无 Headroom：停止阶段估计器，转向 relevance/恢复/缓存复用
      -> 有 Headroom：实现 A0 + M1
  -> E4 M1 / Time / Shuffle（Kill Test 2）
      -> Stage 不超越 Time：降级或换核心创新
      -> Stage 有独立收益：进入正式主表
  -> E5 完整主表、消融、效率、失败分析
  -> 冻结配置后一次性 val-unseen
```

---

## 3. 全局实验纪律

### 3.1 固定项

- 固定 Uni-NaVid 与 NaVid-VLN-CE 的 Git commit，并记录 dirty 状态。
- 固定 Uni-NaVid 权重、EVA-ViT-G 权重及文件 SHA256。
- 固定 Habitat-Sim/Habitat-Lab 版本、场景数据版本、episode 数据版本。
- 固定硬件型号、精度、单环境并发数、warm-up 方法和计时范围。
- 所有成对比较使用完全相同的 episode ID 顺序。
- 第一轮复现使用 `NUM_ENVIRONMENTS=1`；确认显存与稳定性后再考虑并发。

### 3.2 数据划分纪律

| 阶段 | 数据用途 | 允许操作 |
|------|----------|----------|
| Smoke | 5 个固定 episode | 查错误、查字段、查视频，不做论文结论 |
| Calibration | train/val-seen 的固定 30–50 episode，后扩至约100 | 选预算点、阈值、阶段规则，执行 Kill Test |
| Final | val-unseen | 配置冻结后正式评测；不得看结果继续调参 |

### 3.3 每个 episode 必须记录

- `run_id`、commit、配置哈希、episode ID、split、seed。
- SR、SPL、NE、OSR、轨迹长度、执行步数、终止原因。
- 每步 Current/Short/Long/Total Visual Tokens。
- Avg/Peak/P95 Visual Tokens。
- warm-up 后单步 p50/p95/mean latency，阶段估计器与预算执行器开销。
- GPU 峰值显存；必要时记录 CPU 内存。
- 阶段标签、预算档、预算切换次数；Oracle 还需记录标签来源。

---

## 4. 实验块

## E0：官方环境与基线复现（MUST-RUN）

- **目的**：证明代码、权重、Habitat、数据和指标链路正确。
- **任务**：R2R-CE，优先官方提供的最小可运行配置。
- **方法**：官方 Uni-NaVid Online Token Merging，不改代码逻辑。
- **运行顺序**：离线样例（若可用） -> 1 episode -> 固定5 episode -> 30 episode。
- **指标**：SR/SPL/NE/OSR、运行视频、每步延迟、峰值显存。
- **通过标准**：至少1个 episode 正常结束并产生官方指标；5个 episode 连续运行无OOM、无缓存持续泄漏。
- **失败解释**：只说明复现链路未完成，不能判断 IP-Budget 方法价值。
- **产物**：环境锁定文件、基线日志、运行命令、1段可视化视频。

## E1：固定预算扫描（MUST-RUN）

- **目的**：找到“压缩开始伤害性能”的预算区间，为 Oracle 匹配成本。
- **候选**：`B={64,48,32,16,8}`；首轮可只跑 `{64,32,16}`。
- **预算口径**：`B` 是源码 `online_process_tensor(..., length_threshold=B)` 的**短期历史帧数上限**，不是 token 数。当前 `grid:2` 下每个短期历史帧为 4 tokens，因此 F64/F32/F16 分别对应最多 256/128/64 个 Short tokens；当前高分辨率帧另有固定 64 tokens，Long tokens 还需逐步实测。论文中的公平比较统一使用实际 `Avg Total Visual Tokens`，不得直接把 F64 写成“64 tokens”。
- **不变量**：当前帧64 token、视觉编码器、模型权重、长期合并逻辑与阈值保持一致。
- **比较**：Original/F64、F32、F16；趋势明确后补 F48/F8。
- **成功标准**：至少找到一个明显低于F64成本、但产生可测性能损失的 Fixed-Tight 点。
- **失败解释**：若所有较低预算几乎无损，原基线冗余已足够大，应先做更严格预算或重新定义研究问题。
- **目标图表**：SR/SPL—Avg Visual Tokens 初始 Pareto 曲线。

## E2：归一化时间与随机动态对照（MUST-RUN）

- **目的**：排除“导航时间推进”与“预算动态变化本身”的解释。
- **方法**：Fixed-Same-Cost、Normalized-Time、Random-Dynamic。
- **公平性**：Avg Tokens 与目标 Oracle/M1 控制在 ±3%；Random 匹配高预算占比及切换频率。
- **成功标准**：建立可信的非语义动态预算上限，供 E3/E4 比较。
- **失败解释**：若 Time 已达到 Oracle 水平，阶段语义可能没有独立价值。

## E3：Oracle Headroom（MUST-RUN，Kill Test 1）

- **目的**：在开发阶段“给出理想阶段信号”，判断阶段感知是否值得继续。
- **初始阶段**：MOVE、DECISION、GOAL。
- **初始预算**：MOVE=`B16`，DECISION/GOAL=`B64`；High budget 最少保持3步。
- **标签**：冒烟可用参考路径；正式 Headroom 使用 Agent 当前真值位置在线重规划。
- **泄漏约束**：阶段仅控制可见历史数量，不向模型输入正确动作、左右方向或目标答案。
- **比较**：Original/F64、Fixed-Same-Cost、Normalized-Time、Random-Dynamic、Oracle、Reverse-Oracle（推荐）。
- **样本**：30–50 episode 看趋势；约100个固定 calibration episode 作 Kill Test。
- **Go**：同预算下 Oracle 恢复约 1–2pp SR，或多预算点稳定优于 Fixed/Time。
- **Pivot**：Oracle 无稳定收益；停止开发阶段预测器，转向 relevance、循环恢复或缓存复用。
- **目标图表**：同预算主表、Oracle时间线、典型决策点案例。

## E4：M1 与阶段独立价值（MUST-RUN，Kill Test 2）

- **前置条件**：E3 通过。
- **M1组成**：A0阶段估计 + current/completed 分层历史 + recent safety floor。
- **比较**：M1、Normalized-Time、Shuffled Stage、Oracle、Fixed-Same-Cost。
- **Go**：M1 稳定优于 Time，Shuffle 退化，且M1保留可观比例 Oracle 收益。
- **降级**：M1与Time等价；不再以 instruction stage 作为论文核心创新。
- **训练策略**：A0优先零训练；只有 Oracle 明显有效但 A0 噪声成为主要瓶颈时，才开启 A1 小进度头。

## E5：正式论文证据（MUST-RUN + OPTIONAL）

- **主表必须有**：Original、最佳Fixed、Time、M1、Oracle、Avg/Peak Tokens、p50/p95 latency、SR/SPL。
- **推荐补充**：Recency/BATS-style；代码兼容时做 stage-agnostic relevance。
- **消融**：无 safety floor、无 completed anchors、Shuffle、不同预算档、阶段保持时间。
- **统计**：相同episode的 paired bootstrap 95% CI；随机组件默认3 seeds，预算不足时说明限制。
- **失败分析**：转弯错误、目标漏检、循环、早停、超时；重点比较 F64成功/F16失败、Fixed失败/Oracle或M1成功的episode。
- **最终评测**：超参冻结后一次性运行 val-unseen。
- **可选项**：RxR-CE固定子集、M2不确定性扩容、4090复测；不得延误主表。

---

## 5. 运行里程碑与决策门

| 里程碑 | 目标 | 必跑 Run | 通过门槛 | 预计L40成本 | 主要风险 |
|--------|------|----------|----------|-------------|----------|
| M0 | 环境锁定 | R000–R003 | 离线样例和1 episode跑通 | 5–15 GPUh | 旧Habitat依赖、权重/数据权限 |
| M1 | 基线稳定 | R004–R006 | 5 episode无OOM；记录峰值显存 | 3–8 GPUh | 缓存泄漏、日志缺字段 |
| M2 | 固定预算趋势 | R010–R014 | 找到Fixed-Tight点 | 10–20 GPUh | 小样本方差 |
| M3 | Oracle Kill Test | R020–R025 | Oracle通过Headroom门 | 20–40 GPUh | 标签错位、预算不公平 |
| M4 | M1 Kill Test | R030–R035 | M1 > Time且Shuffle退化 | 20–40 GPUh | A0阶段估计噪声 |
| M5 | 主表与论文证据 | R040+ | 完整主表、CI、消融、失败分析 | 30–60 GPUh | 评测时间、val-unseen纪律 |

> 以上是规划值，不是已发生费用。每次批量评测前根据实测 Hz 和 episode 平均步数重新估算。

---

## 6. 当前云服务器操作方案

### 6.1 路径与容量

| 对象 | 路径 | 规则 |
|------|------|------|
| 系统盘 | `/`，30GB | 只放镜像层与少量系统配置 |
| 免费数据盘 | `/root/gpufree-data`，约49GB可用 | 仓库、Conda env、缓存、权重、数据、日志全部优先放这里 |
| 工作根目录 | `/root/gpufree-data/uninavid-workspace` | 所有实验从此目录组织 |

### 6.2 容量决策

- 先使用免费50GB完成代码与最小权重/样例验证。
- 数据盘使用超过约35GB，或下载完整 Matterport3D 前，扩容至150–200GB总容量。
- 数据盘只能扩不能缩；扩容后关机仍按天计费。

### 6.3 L40 到4090迁移门

- 在 L40 上连续跑完固定5 episode。
- `NUM_ENVIRONMENTS=1` 下峰值显存不超过约18–19GB，且无逐episode上涨。
- 满足后克隆到4090实例，使用同5 episode复测。
- 4090验证成功后再释放L40；验证前只关机，不释放。

---

## 7. 当前立即执行清单

- [x] 购买 L40 48GB 按量实例。
- [x] 选择 CUDA 11.8 / Python 3.10 开发者镜像。
- [x] 验证 L40、驱动与免费数据盘挂载。
- [x] 让临时SSH公钥生效并验证免密连接（无需重启）。
- [x] 将 Conda env、package cache、Hugging Face cache 指向数据盘。
- [x] 克隆并锁定 Uni-NaVid、NaVid-VLN-CE、Habitat-Lab v0.1.7。
- [x] 创建 Python 3.8 VLN-CE 环境并安装 Habitat-Sim 0.1.7。
- [x] 运行 Uni-NaVid 官方离线样例。
- [ ] 获得/整理全部数据权限：EVA、Uni-NaVid 权重与 R2R-CE episodes 已完成；MP3D 待签署协议授权。
- [ ] 跑通第1个VLN-CE episode并产出SR/SPL字段。
- [ ] 添加纯观测日志，不改变原始推理行为。

---

## 8. 最终论文图表目标

| 编号 | 内容 | 由哪些运行产生 |
|------|------|----------------|
| Table 1 | 同预算主结果：SR/SPL、Avg/Peak Tokens、p50/p95 latency | E1–E5 |
| Table 2 | Time/Shuffle/Oracle/M1与组件消融 | E2–E5 |
| Figure 1 | 阶段估计—分层历史—预算控制方法图 | M1实现冻结后 |
| Figure 2 | SR/SPL—Avg Tokens Pareto | E1、E3、E5 |
| Figure 3 | episode阶段、预算、token与动作时间线 | E3、E4 |
| Figure 4 | 成功/失败案例 | E5 |

---

## 9. 总止损规则

1. 连续3–4周仍无法产出单episode官方指标：执行D1/D2降级决策，不无限耗在环境。
2. Oracle无Headroom：停止开发阶段估计器，不为了保住题目堆模块。
3. M1不优于Time或Shuffle不退化：阶段语义不能作为核心贡献。
4. token减少但延迟不降：论文只报告计算/token节省，不声称wall-clock加速。
5. 正式主表无法满足同预算公平性：先修实验协议，不进入写作包装。
