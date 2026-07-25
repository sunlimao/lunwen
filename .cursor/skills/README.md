# Academic Skills 使用说明

本仓库项目级 skill：`.cursor/skills/academic-research/`  
全局已同步：`~/.cursor/skills/`（个人 skill + 社区 lifecycle / writing 共 40+ 个）

## 怎么用（推荐）

**直接说人话即可，不必每次点名 skill。**

Agent 会根据你的意图自动匹配并读取对应 `SKILL.md`，例如：

| 你直接说 | 通常会用到 |
|----------|------------|
| 帮我选题 / 开题方向 / 创新点够不够 | `academic-research` |
| 这篇投哪里 / CCF-C 怎么规划 | `academic-research` + 必要时 `select-venue` |
| 帮我写/改实验方案（含临港真机） | `academic-research` |
| 润色这段 Abstract / Intro | `write-abstract` / `polish-prose` / `research-paper-writing` |
| 找相关论文 / 写 related work | `find-papers` / `literature-review` / `draft-related-work` |
| 模拟审稿 / 查 claim | `simulate-reviewers` / `verify-claims` |

只有在这些情况才建议手动 `/技能名`：

- 自动匹配偏了，你想强制某个流程  
- 一次性只要某一个很窄的工具（例如只要 `parse-cfp`）

## 临港真机（已写入画像）

- 地点：上海临港；平台：**共享无人车**
- 节奏：**隔周，一个月约两个周末**
- 论文默认：仿真主表 + 真机 L1 短测加分（见 `references/user-profile.md`）

## 更新画像

改 `.cursor/skills/academic-research/references/user-profile.md` 后，同步复制到 `~/.cursor/skills/academic-research/`。
