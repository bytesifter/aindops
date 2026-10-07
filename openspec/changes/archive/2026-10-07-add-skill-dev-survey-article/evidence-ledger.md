# 证据台账 — add-skill-dev-survey-article

用途：保证文章每条外部断言可归类（`AGENTS-article.md` §3.4/§3.8）。
核源日期：2026-10-06。分级：① 可核实 / ② 观点观察 / ③ 推理 / 未验证。

## 已核实来源（① 可核实）

| 来源 | 日期 | 可核实内容 | 文章用法 |
|---|---|---|---|
| Anthropic 工程博客《Equipping agents for the real world with Agent Skills》 | 2025-10-16（已抓页面确认） | 渐进披露三级；skill 目录结构；代码执行的确定性 | 一 / 六 |
| 同页更新注：Agent Skills 发布为开放标准 (agentskills.io) | 2025-12-18（页面更新注） | 开放标准 | 二 |
| arXiv:2602.12670《SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks》(Xiangyi Li 等) | 2026-02-13（v4 2026-06-14） | 精选 skill 平均 pass 33.9%→50.5%；「最多三个模块的聚焦 skill 优于更大 / 穷举包」 | 五 |
| arXiv:2604.04323《How Well Do Agentic Skills Work in the Wild》(Yujian Liu 等) | 2026-04-06 | 从 34k 真实 skill 检索；收益随真实度下降；Opus 4.6 pass 57.7%→65.5% | 二 / 五 |
| arXiv:2603.29919《SkillReducer: Optimizing LLM Agent Skills for Token Efficiency》(Yudong Gao 等) | 2026-03-31（v2 2026-06-24） | 55,315 个公开 skill；26.4% 缺路由描述；>60% 正文非可执行；描述压 48% / 正文压 39% 且功能质量 +2.8% | 五 / 六 / 七 |
| arXiv:2607.25032《Authoring Agent Skills: A Software-Engineering Approach》(G. Destefanis) | 2026-07-27 | skill 是软件制品；单一职责 / 接口与实现分离 / 行为评测；机制选择规则 | 八 / 九 |
| Red Hat《Building skills for AI agents: pitfalls and best practices》 | 2026-07-28（已抓页面确认） | 能力型 vs 偏好型；脚本边界 + 26% 成本下降；L1/L2/L3 优化；评测 / CI / 安全 | 三 / 四 / 六 / 八 |
| Anthropic《Skill authoring best practices》(官方文档) | 无日期（持续更新） | SKILL.md 正文 <500 行；渐进披露模式；评估 | 六 / 八 |

## 二手 / 社区来源（② 观点观察，正文标注为社区来源）

| 来源 | 日期 | 用法 |
|---|---|---|
| Termdock《Agent Skills Guide 2026》 | 2026（社区） | 「one skill, one verb」；何时拆分 |
| Medium《Structuring Agents, Skills, and MCPs》 | 2026-05-06（二手解读） | 「skill 应被动、workflow 归 agent」的批评观点 |
| Serghei《Agent Skills 101》 | 2026（社区） | 「反射式可移植」是反模式 |

## 来源存疑 / 不采用

| 来源 | 处理 |
|---|---|
| claude.dev《Lessons from building Claude Code》 | 非官方域，标「来源存疑」，不单独承重 |

## 未验证

- 无遗留待核项：原列的四篇 arXiv（`2602.12670` / `2603.29919` / `2604.04323` / `2607.25032`）已全部抓原文核实。
- 无法回溯出处的说法（如各类「触发率 90%」传闻）不进入正文。
