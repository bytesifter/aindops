# Tasks

> 全部编辑以 master @486a00f 的精确原文为旧值锚定；若原文已漂移，先重新对账再改（design Risks）。

## 1. openspec.md——F5「测试下限」正文 + F3 ★行指针化（design D5：首位落地，本 change 自指前提）

- [x] 1.1 更新规范文档 `norms/AGENTS-openspec.md` §二「任务内容边界」列表末尾（「…历史『归档本 change』任务行自本规则起前向失效，不回改。」之后）追加一条正文：`- **测试下限**：凡含「实现代码」任务的 change，[必须] 至少含一个「测试编写」任务（与功能点 TDD 配对互为兜底：配对管顺序，本条管下限）；不含实现任务的 change（纯文档 / 纯规范等）本条不适用，无需豁免声明。`。验证：`Select-String -Path norms\AGENTS-openspec.md -Pattern '测试下限'` 命中且位于 §二 章节内
- [x] 1.2 更新规范文档 `norms/AGENTS-openspec.md` §三 钩子表三行（「依据」列维持「本文件 §二」）：propose 表行「三类任务（代码实现/测试编写/文档更新）各至少一项」改为「含「实现代码」任务的 change 至少含一个「测试编写」任务（无实现任务则不适用）」；apply 表行「开始实施前 | 三类任务各至少一项」改为同前文案；apply 表行「三类已勾选任务各有至少一项」改为「测试下限义务已满足（含实现任务的 change 已有测试任务）」。验证：`Select-String -Path norms\AGENTS-openspec.md -Pattern '各至少一项'` 零命中
- [x] 1.3 指针化 §二 ★行：旧「★ 每项"实现代码"任务完成后[必须]运行对应测试命令确认通过；归档前[必须]运行全量测试确认无回归。」改为「★ 测试执行时机（「实现代码」完成后、归档前）：见 `./norms/AGENTS-test.md` §四.2。」。验证：`Select-String -Path norms\AGENTS-openspec.md -Pattern '运行全量测试确认无回归'` 零命中；同文件 §三 既有同向指针（§四.2）仍在
- [x] 1.4 更新该文档尾部元数据：「最后更新」改 2026-10-27、「版本」改现值次版本号 +0.1（根 AGENTS.md §六.2）。验证：`check_norms.py` ⑥ 元数据检查过且无重复行

## 2. test.md——F1/F2 门禁表行指针化 + F9 锚修正

- [x] 2.1 更新规范文档 `norms/AGENTS-test.md` §4.2 查重行：旧「| 重复模块检查 | 新建文件前 grep 现有代码是否存在相似功能 | 合并而非新建 |」改为「| 重复实现检查 | 新建文件 / 模块前是否已按 `./norms/AGENTS-code.md` §1.6 检查现有实现 | 按 §1.6 重叠分档处置 |」（design D3 口径）。验证：`Select-String -Path norms\AGENTS-test.md -Pattern '相似功能'` 零命中
- [x] 2.2 更新同表提交信息行：旧「| 提交信息 | 提交信息是否语义化、不包含无意义词 | 拒绝提交，要求重写 |」改为「| 提交信息 | 是否符合 `./norms/AGENTS-project.md` §5.1 | 按 §5.1 重写 |」。验证：`Select-String -Path norms\AGENTS-test.md -Pattern '不包含无意义词'` 零命中
- [x] 2.3 修正 §3.2 清单末行锚：旧「- 三层执行时机见 §1.2」改为「- 三层执行时机见 §4.3」。验证：`check_norms.py` ② 章节锚全过；§4.3 标题为「执行顺序」
- [x] 2.4 §4.2 检查表剩余 9 行逐行复述自检（废弃清理 / 硬编码路径 / 魔法数字 / 提交信息指针行 / 归档一致性两行 / 场景覆盖 / 测试运行两行），逐行判定「自有主题 / 指针 / 复述残留」，结论落 `dev-notes/analysis/norm-echo-row-audit.md`；预判归档一致性与测试运行为本文件自有主题、魔法数字行为既有指针行，:130-:131 若无外部权威则记「事实权威、保留」不扩散处理。验证：该 analysis 文档存在且含 9 行逐行判定表
- [x] 2.5 更新该文档尾部元数据（同 1.4 口径）。验证：`check_norms.py` ⑥ 过

## 3. deploy.md——F4 重锁规则权威归 code §1.7

- [x] 3.1 更新规范文档 `norms/AGENTS-deploy.md` §十 两处复述为指针（design D1/D4：指针行不带模态；:240 为 apply 排查新发现、经人确认 2026-10-27 纳入）：①「构建期包依赖」行：旧「[必须] **构建期包依赖**（语言生态依赖，如包管理器）走**加速镜像源或代理**；[禁止] 默认直连官方源。两条强度不同：…」改为「**构建期包依赖**（语言生态依赖，如包管理器）的镜像源策略见 `./norms/AGENTS-code.md` §1.7（依赖管理主题唯一权威）；与**镜像依赖**（硬不变量，上一条）不同，包依赖为**策略义务**（包集随提交变、不可清单化）。」；②「变更源必重锁」段：旧「[必须] **变更源必重锁**：…否则「锁文件与配置」不一致。」改为「**变更源必重锁**：变更镜像源 / 加速源时的锁文件重锁要求见 `./norms/AGENTS-code.md` §1.7（依赖管理主题唯一权威）。」。验证：`Select-String -Path norms\AGENTS-deploy.md -Pattern '直连官方源|连带重锁'` 零命中；`git diff --stat` 显示 `norms/AGENTS-code.md` 未被改动
- [x] 3.2 排查 §十 其余段落与 `AGENTS-code.md` §1.7 的其他重复正文（关键词：镜像源 / 加速源 / 锁文件），命中处逐条判定指针或自有。验证：排查结论附于 `dev-notes/analysis/norm-echo-row-audit.md` 末节
- [x] 3.3 更新该文档尾部元数据（同 1.4 口径）。验证：`check_norms.py` ⑥ 过

## 4. docs.md——G2 §1.8 枚举对齐

- [x] 4.1 更新规范文档 `norms/AGENTS-docs.md` §1.8 分层图第 2 行：旧「层 2  顶层规划层    docs/                       roadmap / architecture / technical（全局技术方案/流程）/ user-guide / api-reference / getting-started」在该行枚举中补「developer-guide / assets」（插到 api-reference 与 getting-started 之间）。验证：§1.8 层 2、§1.2 目录列表与 `norms/agents-defaults.yaml` `layout.docs` 三处子目录集合一致
- [x] 4.2 更新该文档尾部元数据（同 1.4 口径）。验证：`check_norms.py` ⑥ 过

## 5. 全量验证与语义复审

- [x] 5.1 跑确定性检查器：`python skills\_shared\tests\check_norms.py --format json .`，验证 `findings` 空且 `summary.errors=0`、`warnings=0`
- [x] 5.2 复跑守卫脚本（按各自 `--help` 确认传参）：`skills\_shared\tests\check_skill_contracts.py`、`check_skill_copy_sync.py`、`check_skill_residue.py`、`check_skill_self_ref.py`，验证全过——skill 面对被修订的规范表行无隐性依赖
- [x] 5.3 按 and-norm-audit 口径语义复审 ③ 边界与重复、④ 内部一致性两维度：逐条确认 F1–F5 关闭（原文对照 + 修订后文本），复审结论落 `dev-notes/analysis/norm-echo-row-audit.md`「复审」节。验证：该节存在且五条各有「关闭」判定与证据行
- [x] 5.4 跑 `openspec validate "sweep-norm-topic-authority-residue" --type change`，验证 `valid: true`（零 delta + `skip_specs: true` 合法通过）

## 6. 准出核对触发的收口补漏（2026-11-01 复跑）

- [x] 6.1 一致性核对（合并 master 后重跑）报出 WARNING：`norms/AGENTS-test.md` §4.2 门禁表「魔法数字」行锚指向错位（`§二` → 应为 `§1.2`，错位生于 `717523a`，属任务 2.4 九行自检漏网）。收口补一步：锚改 `§1.2`。验证：`check_norms.py` 复跑 0 findings；`dev-notes/test-reports/sweep-norm-topic-authority-residue/consistency-report.md` §「WARNING 1 的处置」留痕
