# 迭代需求：open-ledger-sweep

- 分支：feature/open-ledger-sweep
- 批次：2026.12.13

## 需求清单

- R-1 钉死文档页脚「最后更新」语义：根 `AGENTS.md` §六.2「元数据标准」条目增判据句（「最后更新」= 最后实质修订：内容行变更之日；纯格式 / 锚点 / 链接修正 / 元数据自身更新不算实质修订），`norms/core/AGENTS-docs.md` §1.4 随行同源对齐，两文件页脚 bump（对应 change `pin-doc-footer-semantics`）

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 台账 F-205 拆件之件2：语义未钉死导致页脚时效漂移随内容变更持续累积；姊妹件1 `refresh-doc-footer-freshness` 的刷页脚判据依赖本件产出，先立先合并 |

## 判据摘要

- R-1：根 `AGENTS.md` §六.2 插入判据句与 change design D2 逐字一致；`norms/core/AGENTS-docs.md` §1.4 追加 D3 同源对齐句且判据排除闭集未在该文件复述；两文件页脚 bump（4.19→4.20 / 3.17→3.18）；`check_norms` rc=0；`docs/reference/norm-map.md` 主题行核对零改动；C1 判据读法复核成立（fbcbeb73 例回看）

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
