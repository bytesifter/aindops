# Tasks

## 1. 规范条款修订

- [x] 1.1 `norms/AGENTS-article.md` §3.5 域内新增「人读面声音」小节：三类负向判据（模板化节奏 / 机械对称 / 读者招呼套式）各带指纹家族、密度参考线、人写对照示例，并写明修辞豁免边界（指向 `AGENTS-writing.md` §10.4），验证：`python skills/_shared/tests/check_norms.py .` rc=0
- [x] 1.2 §4.2 检查清单增「AI 味指纹自查」一项（指向新小节），验证：check_norms rc=0 且清单项与新小节互相可寻址
- [x] 1.3 对照 `AGENTS-writing.md` §10.4 全文复核新条款，验证：无一句与「不猎杀修辞」冲突（修辞性单处用法均落在豁免侧）

## 2. 校验侧接线

- [x] 2.1 规则集按新条款重抽取（`and update` 或 skill 流程），验证：规则集中出现声音类 `mode=llm` 规则 + coverage_gaps 记录「密度类无原语」回落
- [x] 2.2 用高密度样本（本仓实测密度前三的文章）跑 `and-article-validate`，验证：报告含声音类 finding，且结论附指纹计数（每千字密度 / 同款开场段数）；低密度对照文章不被误判
- [x] 2.3 `SKILL.md` 校验义务段复核「结论引用计数」要求可执行，验证：报告模板/义务段与新判据形态一致，无缺口

## 3. 基线与收口

- [x] 3.1 对 `articles/` 全量存量跑一轮校验，基线报告落 `dev-notes/analysis/`（文章按指纹密度排序），验证：报告落盘可指认、覆盖 42 篇
- [x] 3.2 全量 checker 回归（check_norms / 相关单测），验证：双绿

## Workflow follow-up

- 存量改稿按基线报告排队（发布侧任务，不阻塞本 change 归档）。
- 三件套由 and-iteration-draft 从 change 工件派生；收口走 and-feature-qualify。
- 若首轮校验发现 llm 判定不稳，按 design D3 后验另立 `prose_density` 原语化 change。
