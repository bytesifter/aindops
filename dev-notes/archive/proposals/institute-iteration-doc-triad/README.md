# 迭代技术方案:institute-iteration-doc-triad

> 本文件是本仓迭代技术方案(迭代层权威,`norms/AGENTS-docs.md` §1.8);openspec change `institute-iteration-doc-triad` 的 design.md 是其落地层加工件,本文件与之一致(D1-D5 对应沉淀)。
> 需求文档:`../requirements/institute-iteration-doc-triad/README.md`(R-1-R-6)。
> 最后更新:2026-11-05

## 一、决策摘要

| 决策 | 内容 | 对应需求 |
|------|------|---------|
| D1 docs_triad 机械定义 | 对 change 名逐一验证三目录同名(`dev-notes/<方案>/<名>/README.md` 存在且非空壳:≥1 个二级标题 + ≥1 个引用锚)+ 互引 grep(requirements 带 `R-<n>`、test-plans 以该标识引用需求项、proposals 含迭代名);per-change 粒度,[禁止] 跨迭代混放;备选「per-worktree 并集」不采纳(表态语义有歧义) | R-2 / R-3 |
| D2 对齐语义分层判定 | 机械面引擎判,语义面(R 项 → 技术决策 → needed 层链覆盖)由 qualify/admit 的 AI 判定并写入报告留痕;引擎不判语义 | R-2 / R-5 |
| D3 fail-closed 一步到位 | 无宽限期、无 warning 档:判据是存在性的,补薄文档成本低,拦住即是提醒;在途存量被拦后按同一判据补齐即过 | R-3 |
| D4 指纹排除治理报告 | `FINGERPRINT_EXCLUDES` 加 `dev-notes/governance/`(消除 T2 回写导致的 master 证据自指过期);三方案文档留在树内——证据指纹必须覆盖含计划的树(faf43de 教训) | R-4 |
| D5 义务条款措辞 | proposals 义务与 §1.8 既有 requirements 触发条款同构(以迭代为单位、[必须] 落点、向前生效);对齐语义小节机械 / 语义分写,措辞与 D1/D2 一一对应,[禁止] 写引擎字段名 | R-1 / R-2 |

## 二、实现顺序

1. 先落规范条款(`AGENTS-docs.md` §1.8)——判据先行,引擎与 skill 均引用它。
2. 引擎 `docs_triad` + `FINGERPRINT_EXCLUDES` + 测试;对存量树跑一次只读验证。
3. qualify / admit 门禁区加指针句校验(qualify v0.5.1 / admit v0.6.2);`config.yaml` context 补全。
4. 回退:引擎改动独立提交可单独回退;规范条款回退不影响引擎(判据内聚自洽)。

## 三、风险与兜底

- fail-closed 拦住不知情的在途迭代 → 门禁报错信息直连补课路径(缺哪个文件、落点模板)。
- 互引 grep 过脆 → 互引锚用 `R-<n>` 约定;grep 失败报错附实际正文片段辅助定位。
- 双门重复劳动 → 引擎一次判定、双门复用同一 `docs_triad` 结果;admit 重判防「准出后删文档」窗口。
