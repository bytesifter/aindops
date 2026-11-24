# Design

## Context

冲突主体（`norms/AGENTS-docs.md` §1.8 常驻台账页条）：「admit 归档后按承接关闭」承认 admit 是关闭执行方，但同句写动作枚举只有「台账四 skill（register / grade / close / dispatch）」。关闭归口的随包权威在三处副本（integration-standards :148 / verify-standards :174 / ledger-contract :39），F-116 将把它们降为 §1.8 指针——降完之后关闭归口的唯一权威落点就是 §1.8 本句，因此本 change 必须先把枚举补齐，指针才有自洽落点。

依据：proposal.md Why；判据 `ledger-standards.md` §五（关闭与归档复核）、根 `AGENTS.md` §六.7（主题单一权威）、`AGENTS-docs.md` §1.8 本条自带「[禁止] 复述台账 schema」边界。

## Goals / Non-Goals

- Goals：§1.8 内「谁可写台账（含关闭）」一处说清且与随包标准现状一致；关闭细则靠指针不展开。
- Non-Goals：不动 committer / 投影语义点（同批 align change 承载）；不展开关闭细则正文；不改任何 skill 文件（降指针归 F-116 change）。

## Decisions

1. **取「枚举加 admit」而非「关闭段改指针」**：写动作枚举属于 norms → skills 的合法引用①「分工指名」，枚举完整性本身就是 §1.8 的职责；只把「关闭」一个词的归口说清（admit），细则指针到 `ledger-standards.md` §五。替代方案（枚举整体删掉改纯指针）否决——分工指名是位置规则的自洽组成，全删会让「台账四 skill」这个体系既有称谓失去规范落点。
2. **admit 的两通道一次说清**：归档阶段批量（`and-feature-admit` 按承接反查）+ 单件手工通道（`and-workitem-close`）——与台账行关闭状态的既有实践一致，避免「admit 只管批量」的误读。
3. **实施顺序定死**：本 change 先落（权威面自洽）→ F-116 降指针 → F-134/F-135/F-136 的 §1.8 committer 语义点可与本 change 同提交窗口先后落。同文件同一行的三处语义点按「归口 → committer/投影」顺序提交，每步独立提交粒度对齐 revert。

## Risks / Trade-offs

- [枚举加 admit 与 ledger-standards §八 派发条款的「治理线单写者」表述交叉] → 关闭细则一律指针，不在 §1.8 展开写动作序列，交叉面为零。
- [三处随包副本降指针前读者仍可见旧措辞] → 同批 F-116 change 收口，报告里注明先后依赖。

## Migration Plan

单提交落 §1.8 归口语义点 → `check_norms.py .` 复跑 → 同批 F-116 / align 依序落。回滚 = revert 单提交。

## Open Questions

（无——台账行已给两个候选修法，本设计按判据选定其一并留痕。）
