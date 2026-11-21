# 验证报告：article-quality-overhaul

- 分支：feature/article-quality-overhaul（HEAD 收口前 1a6c4538）
- 受众面：人读面 = 要点+各区小节；交接面 = 各表格固定列语义；机器读面 = 无
- 档位（profile）：delivery
- 验证标准版本：references/verify-standards.md 2.9
- 代码指纹：84fb42e97b6f4a9d8102763192bd6214890fadc0a7063daef2b7db312b2a27ae

## 要点（先看这里）

- 本轮验证：全链绿——11 步全执行、零阻塞，门禁终态 allowed=true / reasons=0。
- 证据：unit 2 单位产出（andops 542 cases / cli，均 pass，指纹 84fb42e）+ checks shell-syntax rc=0；systest / e2e 计划表态豁免；build 空清单幂等（零工作负载）。
- 需要你处理 / 异常：无阻塞项；一条范围偏差（基线 8/42 篇，已在基线报告与下方偏差表注记）交 admit 收口轮登记。

## 门禁判定

| 项 | 判定 | 理由 |
|----|------|------|
| change 完整性 | complete | 三 change tasks 7/7、8/8、8/8 全勾（apply 全程留痕），openspec validate 全 valid |
| 迭代解析 / 三件套齐备 | 迭代解析=ok / R=ok / D=ok / T=ok / 互引=ok | `docs_triad` 全 ok；test-plan 含 test-stances 机器读段（unit=needed / systest,e2e=not_needed 带理由） |
| 形态声明 / 复核结果 | 未声明（非纯文档） | 本轮含 skills/ python 代码改动，纯文档豁免不成立（引擎 pure_doc.review=not_declared） |
| 本地镜像同步 | 已同步 | `local_copy_sync.py` mirrored=0 / removed=0（副本先前已再生，check_skill_copy_sync rc=0） |
| 环境快照 | 101（解析自 .dsh/machines/active，2026-11-20 23:56） | HOST=192.168.56.101，SSH_USER=root |
| 机器名硬编码自查 | 无命中 | `machine_pinning.items=[]`，exempted_changes=[]；advisory 非阻断 |
| assess（and-feature-assess） | allow | 收证后、推送前执行（`--dir . --ref HEAD --profile delivery`）：findings=[]，recommended_disposition=allow；本 skill 自行计算 allowed 并留痕 |

## 验证闭环步骤

| 步骤 | 结局 | 结果 / 理由 |
|------|------|-------------|
| 1. 固化 | 执行 | 内容三提交（f8043512 / 27dd384c / 74d77503）+ 三件套（dfb79e61）+ 验证产物提交 |
| 2. 同步主干 | 执行 | merge master --no-edit（1a6c4538），仅台账两文件、零冲突 |
| 3. 冲突解决 | 不适用 | merge 无冲突 |
| 4. 一致性核对 | 执行 | 可复核 CRITICAL 数：0；WARNING 1（规则集存用户缓存，F-57 暂缓域）记账——明细 `test-reports/consistency-report.md` |
| 5. 推送 | 执行 | push -u origin feature/article-quality-overhaul（trace 2649c3bf），验证产物随分支复推 |
| 6. 检出 | 执行 | 101 供给：base clone 复用 + fetch + worktree add @1a6c4538 |
| 7. 单元测试 | 执行 | `test --layer unit --app andops` pass（542/542，34s）；`--app cli` pass；均指纹 84fb42e |
| 8. 构建/部署 | 执行（空集） | `build` 幂等成功零镜像产出（零工作负载声明）；up 无对象 → not_applicable |
| 9. 系统内 / 端到端 | 不适用 | systest / e2e 计划表态 not_needed（带理由，G3 记豁免）；无 skipped(waived) |
| 10. 证据 | 执行 | latest/（5 件）+ runs/（10 件闭集件）回传入库；三项验收：①集合相等 ②blob 相等（统一 git hash-object）③目标机工作树 status 输出为空（原值 = 空，CLEAN_END） |
| 11. 提交并推送 | 执行 | 验证产物 + 报告随分支提交推送 |

## 阶段耗时与目标

| 阶段 | 本轮耗时(秒) | 目标(秒) | 偏差 | 建议 |
|------|-------------|---------|------|------|
| unit(andops) | 34 | — | — | 无 |
| unit(cli) | —（summary 未含 timing 字段） | — | — | 无 |
| static | —（同步模式未记） | — | — | 无 |
| e2e | not_applicable | — | — | — |

## 偏差记账

| 位置 | 偏差 | 判定依据 |
|------|------|---------|
| 任务 3.1（voice change） | 台账 D-21「42 篇」为跨 5 项目统计；本仓 `articles/` 全量实际 8 篇，基线按 8 篇落盘并注记 | 三态「不适用（对象不在本仓）」——跨仓不可编辑，verify-standards §八 记账继续；跨仓部分交 admit 登记结转 |
| ssh 执行 | 通道 stderr 噪声致 pwsh 报 exit code 1（deploy 消息走 stderr），实际各步 rc=0 已按输出原值核 | 记账继续（工具通道现象，非被测对象缺陷；F-12 同域） |
| 回传验收 ② | 首验 blob 不等系验收脚本算法不一致（本地 sha256 vs 目标机 git hash-object） | 以统一算法复验后全部相等——判定以复验值为准，首验方法偏差记此 |

## 三件套语义对齐结论（AI 判定）

| 迭代 | 链覆盖（R 项 → 技术决策 → needed 层通过标准） | 结论 | 理由 |
|------|----------------------------------------------|------|------|
| 2026.11.20-article-quality-overhaul | 全覆盖：R-1/R-2 → D1/D2 → unit(andops) 通过标准（内含锚定 gap 与 BOM 回归）；R-3/R-4 → D4/D5 → 静态守卫 check_norms；R-5 → D3/D5 → unit(cli) + 规则集两向验证；R-6 → D6 → 基线报告落盘 | 对齐 | 六条需求均有可验收判据且判据均在通过标准节以同一 R 编号出现；无缺口 |

## 内容面审计

> 按迭代页脚 `**内容面**=mixed` 路由（closeout-orchestration §三）。

| 面 | 审计载体 | 结论 | 报告路径 / findings 摘要 |
|----|----------|------|--------------------------|
| norm | and-norm-audit（增量复核） | pass（八维全过，无确证问题） | `test-reports/norm-audit-increment.md`；全量基线见 admit 收口轮 20261120-181126 |
| code | 不适用（无 audit 面） | 不适用 | skills/ python 改动由 unit 层证据覆盖（21 用例） |
| article | 不适用（本轮 articles/ 正文零改动） | 不适用 | 声音 / 引用条款的校验实效由两向验证承载（违规 2 命中、存量 0 误报） |

## 实施发现与去向

| 发现 | 去向 |
|------|------|
| 台账 D-21 证据「跨 5 项目 42 篇」与本仓实况（8 篇）差异，D-21 行的口径宜补「本仓 8 篇」注记 | 登记（master 侧 and-workitem-register 于收口轮处理；qualify [禁止] 改台账） |
| C 表 lifecycle.json 落 `test-reports/`（契约第二 glob 合法位置）规避「活跃进度件不在指纹排除面」的指纹失效——F-93 同源问题的本轮内缓解 | 结转（F-93 已派发 reclaim-and-fingerprint-scope 承载，本注记供其复核引用） |
| 未锚定 pattern 正则的 lookbehind 需两段定长组合（`(?<!A\d\d\s)(?<!A\d\s)`），规则作者易踩 | 结转（SKILL.md 原语表已文档化 match 语义 + 抽取期 gap 校验，fix-engine-silent-pass 已承载） |
| 规则集存用户缓存不入库，跨机复现依赖缓存 key 重算 | 暂缓（F-57 复议触发点：规则集复现性设计评审时） |

## 图例

- 短把手：<迭代> = `dev-notes/feature/2026.11.20-article-quality-overhaul/`；<change> = 本分支携带的 fix-engine-silent-pass / add-article-human-voice-clause / add-cross-article-ref-clause。
