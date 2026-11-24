# Design

## Context

三处复述面（F-116 证据）：`integration-standards.md:148`、`verify-standards.md:174`、`ledger-contract.md:36-39` 均整句复述 §1.8 的台账口径（门禁不参与 / 承接行更新义务 / 关闭归口）。权威面定稿由同批 `converge-ledger-close-owner-wording`（关闭归口）与 `align-norm-surface-with-ledger-projection`（committer / 投影）承载——本 change 是三者之后的第一消费者，只做「删复述、留指针、保私有执行面」。

依据：proposal.md Why；判据 `norms/AGENTS-skill.md` §四、根 `AGENTS.md` §六.7；同族先例 F-62（双正文收敛）与 F-135（本批同模式先落者）。

## Goals / Non-Goals

- Goals：同一台账口径全文唯一权威 = `AGENTS-docs.md` §1.8；三处随包标准各留一行指针 + 各自私有执行面。
- Non-Goals：不改三处 skill 的执行语义（步骤、顺序、产物不变）；不动 `ledger-contract.md` 的非复述部分（事件面操作细节是其职责本体）；不改 §1.8 正文（前置 change 已定稿）。

## Decisions

1. **降指针模式与 F-135 同款**：删整句复述，替换为「口径与判据见 `./norms/AGENTS-docs.md` §1.8（带 §锚）」一行指针；该 skill 在台账动作中的私有步骤（qualify 写进展、admit 归档后按承接关闭的触发时机）保留——这些是执行面不是规则正文，归属随包正确（根 `AGENTS.md` §六.8 Q1）。
2. **`ledger-contract.md` 特殊处理**：:36-39 的复述句降指针，但该文件作为台账写入口的操作契约（append 命令、事件 schema 指引）保留——操作面指针化不适用于命令契约本体，避免把「怎么调 ledger.py」误删。
3. **实施顺序定死**：converge（归口自洽）→ 本 change 三处降指针 → align 的 §1.8 回写提交窗口内先后落。三处改动各自独立提交，revert 粒度对齐。

## Risks / Trade-offs

- [指针行成为死链（§1.8 锚号变更）] → §1.8 是编号稳定小节（§1.8 编号由 `AGENTS-docs.md` 结构守护，check_norms 校验锚有效性）；锚失效即 checker 红，可机械发现。
- [skill 读者失去内联口径读感] → 指针行附带一句「执行面职责」摘要（非规则正文），读感损失限定在跳转一次。

## Migration Plan

converge 落定 → 逐处删复述留指针（三处各一提交）→ `check_skill_contracts.py` + `check_norms.py .` 复跑全绿。回滚 = 逐提交 revert。

## Open Questions

（无——降指针模式有同批先例，三处落点由台账行行号锚定。）
