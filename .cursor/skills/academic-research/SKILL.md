---
name: academic-research
description: >-
  Guides VLN/robotics paper ideation, CCF venue targeting, innovation checks,
  experiment plans, and academic writing for this user's constraints (part-time,
  Lingang shared unmanned vehicle, NoMaD/Uni-NaVid notes). Auto-use when the
  user says 帮我选题, 选题, 开题, 论文思路, 创新点, 投哪里, CCF, 实验方案,
  会议投递, research proposal, or asks for paper planning/writing for navigation/VLN
  — even without naming this skill.
---

# Academic Research（个人定制 · VLN / 具身导航）

面向本用户的科研全流程助手。通用写作规范优先调用社区 skill（若已安装）：
`research-paper-writing`、`research-paper-lifecycle-*`。本 skill 负责**站位、约束、投递与实验决策**。

## 何时启用

用户提到：论文思路 / 创新点 / 投哪里 / CCF / 开题 / 实验方案 / Intro / Abstract / 会议 / 写作 / HyperDCM 续作 / NoMaD 论文 / VLN 选题。

## 启动时必做

1. 读取 [references/user-profile.md](references/user-profile.md)（约束与真机资源）
2. 按需读取：
   - [references/knowledge-map.md](references/knowledge-map.md)（近月学习笔记地图）
   - [references/venues.md](references/venues.md)（CCF 投递）
   - [references/innovation-checklist.md](references/innovation-checklist.md)
   - [references/experiment-templates.md](references/experiment-templates.md)
   - [references/writing-templates.md](references/writing-templates.md)
3. 需要精读某篇时，优先用仓库 `学习笔记/` 已有总结，再补 PDF/arXiv

## 工作流路由

按用户意图进入对应阶段；可一次做多阶段，但每阶段先给 **≤10 行结论**，再展开。

| 意图关键词 | 阶段 | 输出 |
|------------|------|------|
| 选题 / 思路 / 开题 | S1 Ideation | 2–3 候选题 + 与已读工作切割句 |
| 创新点 / contribution | S2 Innovation | 三件套 + 反增量检查表 |
| 投哪里 / CCF / deadline | S3 Venue | 主投/备投表 + 页数与实验下限 |
| 实验方案 / 消融 / 基线 | S4 Experiment | 协议 + 表设计 + 算力/真机日程 |
| 写作 / Intro / Abstract | S5 Writing | 大纲或段落；英文 IMRaD |
| 审稿视角 / 拒稿风险 | S6 Review | 攻击点清单 + 补实验建议 |

### S1 Ideation（选题）

约束硬规则（违反则否决或降级）：

- 主实验：**仿真可闭环**（Habitat / 轨迹评测）；真机仅补充
- 不复现 Uni-NaVid 全量 3.6M；不把「全面 SOTA」当目标
- 相对 HyperDCM：禁止纯同故事参数改进；须换问题维（语言 / 轻量 / 越野 / 部署）
- 时间：每周约 15–20h；临港真机 **隔周、月均约 2 个周末**

输出模板：

```markdown
## 候选方向（按推荐序）
### 方向 X
- 一句话问题：
- 相对已读切割：（vs Uni-NaVid / NoMaD / HyperDCM / FLM）
- 方法最小可行核：
- 仿真闭环怎么验：
- 临港真机怎么用（可选加分）：
- CCF-C 可行性：高/中/低 + 理由
- 风险与 3 个月里程碑：
```

### S2 Innovation（创新点）

必须填齐「问题新 / 方法新 / 验证新」至少 **两项为真**。  
跑一遍 `innovation-checklist.md`；标红项必须改故事或补实验。

### S3 Venue（投递）

默认策略：第一篇 **稳健冲 CCF-C**，会址优先 **PRCV（中国）/ ICIP（亚洲，如 2027 新加坡）**；WACV 等欧美会作备投。强结果再冲 **IROS / RA-L（B）**。  
查 `venues.md` 与仓库 `技术路线/`；提醒用户核对当年 CFP（截止日期会变）。

### S4 Experiment（实验）

默认栈：

| 层 | 默认 |
|----|------|
| 骨干候选 | NoMaD（已复现中）或轻量 VLA（勿一上来全量 Uni-NaVid） |
| 主指标 | SR / SPL；CL 题必加 Drop |
| 消融链 | 无模块 → 朴素基线 → 完整方法（至少 3 档） |
| 算力 | 云 4090；预算见 user-profile |
| 真机 | 见下「临港真机协议」 |

**临港真机协议（写入实验方案时必选一档）**：

| 档 | 何时用 | 做什么 | 论文表述 |
|----|--------|--------|----------|
| L0 | 默认 | 不用真机 | 纯仿真 |
| L1 | 方法稳定后 | 月 1 次：10–30 条短测 / 拍照轨迹 | 「limited real-robot validation」 |
| L2 | 冲 B 或系统文 | 2–3 次周末：固定路线对比基线 | 独立 Real-World 小节 + 失败分析 |

真机注意：资源**共享、非专属**；到场优先对接环境/预约；实验脚本须在苏州云端预跑通。

### S5 Writing（写作）

- 中文：开题 / 汇报用 `writing-templates.md` 中文骨架
- 英文：Abstract→Intro→Related→Method→Exp→Conclusion
- Intro 贡献句必须能对应实验表
- 若已装 `research-paper-writing`，章节润色按该 skill；本 skill 管 claim–evidence 对齐

### S6 Review（审稿预演）

至少列出 5 条「审稿人会攻击什么」+ 对应补救（实验/改写/降 claim）。

## 与社区 skill 协作

| 任务 | 优先 |
|------|------|
| 段落学术英文润色、IMRaD 规范 | `research-paper-writing` |
| 文献发现、引用核验、rebuttal、投稿清单 | lifecycle 系 skill |
| 选题是否符合本人约束、CCF 路径、真机怎么写 | **本 skill** |

## 仓库锚点（学习笔记）

默认阅读根目录：

`学习笔记/` — 含 Uni-NaVid、HyperDCM、NoMaD 复现、FLM、LAW、越野综述、VLN 路径与必看清单。

更新知识地图时改 `references/knowledge-map.md`，勿臆造未读论文为「已读」。

## 回复风格

- 使用简体中文（用户要求）
- 先给可执行结论，再展开
- 区分「建议」与「硬约束」
- 不承诺录用；只给命中率与缺口
