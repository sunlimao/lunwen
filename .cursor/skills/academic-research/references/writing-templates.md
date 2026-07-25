# 写作模板（开题 / 英文稿）

## 中文开题「一页纸」

```markdown
# 题目：
## 1. 背景与缺口（0.5 页）
- 领域现状（引用 LAW/FLM/已读）
- 缺口（1–2 句，对准你的模块）

## 2. 研究内容
- 问题形式化
- 方法概述（1 架构图说明）
- 与 Uni-NaVid / NoMaD / HyperDCM 的差异

## 3. 实验计划
- 仿真主实验
- 临港无人车：L0/L1/L2（写明隔周两个周末的用法）

## 4. 预期贡献与投稿
- 贡献 3 条
- 第一目标会议（CCF-C）与时间点
```

## 英文 Abstract（约 150–200 words）

结构：Context → Gap → Method → Setup → Key numbers → Implication  
数字须已有实验支撑；无数字则写 qualitative 且不夸大。

## Intro 六段骨架（机器人学习常用）

1. 应用动机（导航 / VLN）  
2. 主流范式局限（点名 2–3 类）  
3. 关键洞察（你的）  
4. 方法概述（名字 + 机制）  
5. 实验宣称（对哪些 setting、相对谁）  
6. Contributions 条目（与实验表一一对应）

## Related Work 分组建议

- Diffusion / NoMaD 系导航  
- VLN / VLA（Uni-NaVid 等）  
- Continual learning for robotics（若相关；含 HyperDCM）  
- Memory / scene graph / hyperbolic（若用到）  

每组末句：**定位本工作差异**。

## Claim–Evidence 表（写作时必填）

| Claim 句 | 支撑图表 | 若审稿质疑则降级为 |
|----------|----------|-------------------|
| | | |

## 真机段落示例（L1）

> We further conduct limited real-robot trials on a shared unmanned vehicle platform at our Lingang laboratory (approximately two weekend sessions per month). These trials are intended as qualitative/sim-to-real sanity checks rather than a large-scale real-world benchmark; primary quantitative conclusions are drawn from simulation.
