# Tasks

## 1. §七 报告口径重写（audit-standards.md 0.4 → 0.5）

- [x] 1.1 重写 §七 为两面口径：结论页（头条计数行 / 只读声明 / 动词要点 / 残留清单含「它是什么」列）+ 证据附录（判据字段投影 + 复跑命令 + 口径与记因）；删除旧「列 → 来源」映射表；写入受控动作词表（5 词映射表：可回收 / 需固化 / 可弃 / 裁决 / 待确认 → E 与双轴来源 → 交接去向）。验证：§七 保留「[禁止] 严重度排序」「[禁止] 标准外分类」条款；「它是什么」标注喂 §5.1 合成输入；净增 ≤ 约 30 行。
- [x] 1.2 写入三条排版禁令（结论页禁 `(` `)` `∧` `¬` 与提交短哈希；每条判定 [必须] `#` 编号回指附录；零条目节整节省略）、组装顺序条款（先按脚本 JSON 机械转录附录、后写结论页回指）、头部 4 行记因（原 9 条记因块与尾随行合并下沉）、同质对象折叠规则（结论页折行、附录逐条）。验证：条款与 design.md D3 / D4 / D8 / D9 一一对应，纪律条数 ≤ 5。
- [x] 1.3 更新 §七 版本记录补 0.5 条目与文末版本号；核对判据层与提交义务零改动。验证：`git diff skills/and-worktree-audit/references/audit-standards.md` 显示改动仅落在 §七 与版本记录 / 版本号，§一 / §三 / §四 / §5.3 / §八 无 diff。（执行备注：§八 仅修正 204 行失效锚「§七四块结构 → §七两面结构」——§七 重写的必然连带，提交义务条款零改动；否则标准自相矛盾）

## 2. SKILL.md 同步（0.2.0 → 0.3.0）

- [x] 2.1 更新义务·报告的口径指针（两面结构）与执行流程 Step 6（拆为「转录证据附录」→「撰写结论页回指」两步）；补版本记录条目与文末版本号。验证：SKILL.md 保持指针式、不复述 §七 正文（AGENTS-skill 分层纪律），`git diff` 无判据正文出现。
- [x] 2.2 微调 frontmatter description（提及结论页 + 证据附录两面与 5 秒扫读目标）。验证：frontmatter YAML 解析合法（`python -c "import yaml,sys;yaml.safe_load(open('skills/and-worktree-audit/SKILL.md',encoding='utf-8').read().split('---')[1])"`）。

## 3. 装配面同步与守卫

- [x] 3.1 同步 `.opencode/skills/and-worktree-audit/` 两文件副本。验证：与 `skills/and-worktree-audit/` 对应文件 diff 为零。
- [x] 3.2 运行技能契约守卫与 openspec 校验。验证：`python skills/_shared/tests/check_skill_contracts.py` 退出 0；`openspec validate "recast-worktree-audit-report-for-human-reading"` 通过。

## 4. 实跑验收（0.5 口径首跑）

- [x] 4.1 在 master 执行入口跑一轮 and-worktree-audit 产出 0.5 口径报告。验收：结论页 ≤ 约 20 行；头条含在途 / 残留 / 待确认计数与 tip；要点为动词行且分组不排序；每条判定带 `#` 编号；对结论页 grep `∧` `¬` `(` 与 7 位短哈希均无命中（禁令自检）。（执行备注：报告 `dev-notes/analysis/20261107-worktree-audit-twoface-run.md`，提交 `cc17ee6` 已推送；头条 1 在途自指本 change；自检抓到并修正一处头条全角括号违规后方落盘——禁令 grep 机制有效；正文区非空约 17 行；唯一 7 位哈希为头条 tip 指纹属标准豁免）
- [x] 4.2 验收附录：逐对象字段投影仅含 §四 / §5.3 引用字段、复跑命令可直接粘贴执行、编号与结论页一一对应；确认历史 3 份报告零改动（`git status dev-notes/analysis/` 无既有文件变更）。（执行备注：附录 #1–#7 全带复核命令；E4 两行的 L2.5 定谳承上轮逐字节同集 + 本轮 3 锚点抽样复验；`git status` 仅新增报告文件，既有 4 份历史报告零改动）
- [x] 4.3 观察头条总数对突发异常（残留计数跳变）的感知是否足够，结论写入该报告版本记录——未决项就此收口或保留观察。（执行备注：结论已写入报告版本记录——感知足够：E 17→14、幽灵 12→9、在途 0→1 每次跳变头条可见并经历史轮对照逐项归因，无需数量级标记；proposal 未决项就此收口）

## Workflow follow-up

- 实跑验收通过后按 and-feature-qualify 收口（提交 / 推送 / 合并 master），再归档本 change。
