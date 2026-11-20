# 规范体系审计报告（本轮变更面）

- 触发：`and-feature-qualify` 内容面审计路由（迭代页脚 `**内容面**：norm`，判据 `_shared/references/closeout-orchestration.md` §三）
- 审计对象：本轮改动的四个规范文件（根 `AGENTS.md`、`norms/AGENTS-project.md`、`norms/AGENTS-docs.md`、`norms/AGENTS-glossary.md`）+ 全仓确定性检查
- 判定依据：`AGENTS.md` §六 元规则与各规范条款（八维度口径见 `and-norm-audit/references/audit-standards.md`）
- 只读：本报告不改任何规范文件

## 一行结论

全仓确定性检查 0 error / 0 warning；八维度中 7 维通过、1 维待确认（时效性），确证问题 0。

## 判定板

| 维度 | 判定 | 说明 |
|------|------|------|
| ① 归属与加载 | 通过 | 发布语义在 `AGENTS-project.md` §5.3（通用开发规范）；docs 页脚规则在 `AGENTS-docs.md` §1.4（格式权威）；§六.2 只留分派与指针 |
| ② 交叉引用 | 通过 | 新增引用目标均存在、§锚可达（`check_norms` 0 发现）；一处路径写法入待确认区 |
| ③ 边界与重复 | 通过 | 版本语义正文唯一在 §5.3；`compatibility.md` §7 为参照系表格（信息项提示） |
| ④ 内部一致性 | 通过 | §六.2 分派、§1.4 规则、glossary 条目三者口径一致（产品版本 1.3.0 / 文件修订号 x.y） |
| ⑤ 可执行性 | 通过 | 「最后变更所属发布」可由发布时人工判定；页脚语义无机器校验（信息项） |
| ⑥ 元数据 | 通过 | 四个规范文件版本递增、最后更新刷新；docs 32 份页脚统一三段且日期刷新；`check_norms` 0 发现 |
| ⑦ 语言政策 | 通过 | 中文正文、术语保留英文；`check_norms` 0 发现 |
| ⑧ 时效性 | 待确认 | `compatibility.md` §7「现行 1.3.0（发布事件待打）」为状态断言，发布 1.4.0 后需同步 |

## 确证问题区

- 无

## 待人工确认区

- **⑧ 时效性 / 同步触发行未写明**：`docs/architecture/compatibility.md:101` 的「`1.3.0`（发布事件待打）」是状态断言；依据 `norms/AGENTS-docs.md` §1.3 精确端纪律（事实可入正文但带版本戳、文档背同步义务）。缺「下一次发布时要改本行」的触发行，1.4.0 后易腐烂。证据强度：语义·存疑。
- **② 引用路径写法**：`docs/architecture/compatibility.md:101` 以 `norms/AGENTS-project.md`（仓库根相对）引用规范，而非 `AGENTS.md` §六.4 的 `./norms/AGENTS-x.md` 形式；docs 内既有写法同型（如 `charter.md` 的 `../norms/`）。需人判「§六.4 是否适用于 docs 正文」。证据强度：语义·存疑。

## 信息·通用项区（非不合规）

- ③ `compatibility.md` §7 表格复述了「主 = 代际 / 次 = 发布 / 补 = 修复」一行判据，权威仍在 `norms/AGENTS-project.md` §5.3；docs 为参照系，提示后续避免在该表继续扩写规则。
- ⑤ docs 页脚语义（最后变更所属发布）由人工在打 tag 前核对，无机器校验器；风险已知，暂不建检查器。

**最后更新**：2026-11-20
**版本**：0.1
