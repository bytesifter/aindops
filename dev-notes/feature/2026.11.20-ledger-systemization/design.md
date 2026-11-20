# 迭代方案：ledger-systemization（台账系统化裁决批）

- 分支：feature/ledger-systemization
- 批次：2026.11.20

## 背景与约束

- 台账事实与读面同体（写入在机制之外）是 F-68 / F-76 / F-73 / F-119 的共同根源；D-27 裁决定案存储形态 = 仓内 append-only JSONL 事件源 + 生成投影。
- 多 worktree 迭代模型排除 SQLite 入 git；git-native 哲学排除外置 tracker。
- D-26 同批裁决：raw 证据外置 + manifest（B1）、软预算监控先行、[禁止] 历史重写、archive 不动。
- 三 change 承接台账九行（`3dcb3bea` 已推送）；`ledger-query-dispatch` 硬依赖事件面。

## 决策摘要

| # | 决策 | 来源 change / design 锚 |
|---|---|---|
| D1 | 事件存储 = 按月分片 JSONL（追加时刻分月，无迁移切换点） | event-store design D1 |
| D2 | 并发互斥 = check-and-set（mtime + 字节哈希），冲突即停不自动回滚 | event-store design D3 |
| D3 | 写入即提交：append 成功自动提交（事件文件 + 投影，committer = CLI），失败按偏移回退 | event-store design D4 |
| D4 | 投影 = 全量重放 render（doc_header 契约定版为模板常量；版本尾 e<事件数>） | event-store design D5 |
| D5 | checker 升级 = 内嵌 render 复算全量对拍（单一实现不复制） | event-store design D6 |
| D6 | 迁移守恒 = 沙箱重放四项对拍，不过即整体不落地 | event-store design D7 |
| D7 | 查询面 = query 五维 + stats 吞吐锚（JSON stdout）；在途派生改事件源（迁移 register 形态兼容） | query-dispatch design D1/D2 |
| D8 | 受理 = accept 四问 assess 非 gate；复发行去向列前缀（编号列保持纯 ID 兼容 ID_RE，design D4 注记） | query-dispatch design D3/D4 |
| D9 | raw 外置 = zip 双侧原生 + manifest 哈希对原始字节 + 解压回读守恒；外置根入 deny-list | volume-budget design D1/D2/D6 |
| D10 | 预算 = 四分项软线 + 治理轮测量（超线登记不阻断）；红线成文 | volume-budget design D3/D4 |

## 关键取舍

- 投影全量重放优于增量：事件量级（147 事件）亚秒级，简单性与可对拍性优先。
- 复发注记改去向列前缀：编号列形态受 checker `ID_RE` 约束（apply 揭示，design D4 已记注记）。
- `issues.md:87` 断表随迁移投影自然消除；backlog 断表（F-120 承接）本批不动。

## 下游承接项

- 同迭代三 change 一并准出；`ledger-query-dispatch` tasks 5.2 演练留痕已产（`test-reports/query-dispatch-drill.json`）；`repo-volume-budget` 4.4 / 5.2 为外部触发点依赖（验证报告记账）。
