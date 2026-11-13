# 回收契约

## 1. 定位与读者

- **本文**：回收契约的**文档投影**；权威正文在 [`../../../skills/_shared/references/reclaim-contract.md`](../../../skills/_shared/references/reclaim-contract.md)。
- **读者**：admit / tidy / discard 作者、环境维护者。
- **不覆盖**：删除前置判据与终态核查（归 `skills/_shared/references/safety-redlines.md` §三）；入口 `recycle` 判据（归 `norms/AGENTS-deploy.md` §3.2）。

## 2. 对象与 owner

每对象一个主回收（本轮）与一个兜底（漏项 / 存量）：feature 分支 / 本地工作树 / 目标机工作树 / ns + 镜像 tag / Job / pod / change / 会话。

## 3. 授权三档

- 甲：未合并对象 → 逐对象授权 + 丢失清单。
- 乙：已合并载体残留 → 批量清单 + 一次授权 + 全量尖端 SHA。
- 丙：已合并集群残留 → 入口 `recycle --ns --branch` 显式指认。

## 4. 四态账

所有载体共用同一词汇；[禁止] 各写一套。可删性判据与载体无关，载体只决定执行命令。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：[README.md](README.md)（契约族导航）、[../system-model.md](../system-model.md)（系统模型）
