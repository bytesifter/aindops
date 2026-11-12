# 静态自检四件（R-5 判据留痕）

- 时间：2026-11-12 16:57:51（本地 Windows 开发机；此四件为守卫复核留痕，证据层 = 101 入口分层取证）
- check_norms.py . ：rc=0；输出尾行「规范一致性：errors=0 warnings=0」
- check_skill_contracts.py：rc=0；输出「[skill-contracts] 契约守卫：0 处命中（四面 0 / 旧名 0 / 模态 0 / 章结构 0 / frontmatter 0 / 模板声明 0）」
- check_issue_ledger.py .：rc=0；输出「[issue-ledger] OK」
- priority.weights 之和：100（python -c yaml 解读，bands/floors/pick_n 键齐）

四件退出码均 0 → R-5 判据满足。