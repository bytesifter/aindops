# 规范审计（内容面 norm）

- 时间：2026-11-13
- 对象：`norms/` core/business 拆分 + `AGENTS-skill.md` 类型条款 + docs 2.x 规范引用面
- 确定性检查：`python skills/_shared/tests/check_norms.py .` → errors 0 / warnings 0
- 语义抽检：①层归属（core/business 指针在 AGENTS-test/docs/writing 头部，未复制正文）；②交叉引用（新增 `norms/business/*` 只被 core 指针引用，未被路由表误列）；③边界与重复（core 契约与 business 约定分文件，无同一主题双份正文）；④语言政策（简体中文；技术术语保留英文）
- 结论：**通过**，无阻断项；`check_norms` 为确定性证据，语义抽检为本次准入的补充记录。

**最后更新**：2026-11-13
**版本**：1.0
