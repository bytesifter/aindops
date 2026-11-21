# Design

## Context

体积现状与裁决见 proposal.md「Why」。约束：证据可指认哲学（外置不等于不可复核，manifest 必须使外置件可校验、可寻址）；本机 Windows + 目标机 Linux 双侧工具差；`AGENTS-test.md` 留档闭集文本正被在途 reclaim 批次占用（基线约束，见 D5）；治理轮已有游离物审计面（`governance-standards` §物主三分），预算测量应挂接既有报告契约而非新起报告。

## Goals / Non-Goals

**Goals**

- raw 增长面停止入仓：新 raw 一律外置 + manifest 指针。
- 存量 41 件迁出，仓内只剩可校验清单。
- 体积可见：四分项预算软线 + 治理轮机械测量，超线记台账。
- 红线成文：历史重写 [禁止]；archive 不动。

**Non-Goals**

- 已入库历史的体积缩减（git 历史不动，D4 红线）。
- `runs/` 闭集四件的留仓形态调整（仍留仓，闭集文本修订属协调任务）。
- 事件面归档自动化（`ledger-event-store` 已按月分片，归档动作属未来治理轮）。
- 硬门禁（软监控先行，硬线待预算数据积累另评）。

## Decisions

**D1 manifest 落仓 + 契约落点**
`dev-notes/raw/manifest.jsonl`（单行 JSON：`{path, sha256, bytes, archive: <外置相对路径>, round, ts}`）；契约文本放 `skills/_shared/references/`（跨能力消费：qualify 收证、tidy 审计、discard 回收都读它——作者集跨能力，按 §六.8 Q1 归 _shared references）。备选 dev-notes 内 README 契约（消费方在 skills 侧，弃）。

**D2 外置根与压缩形态**
外置根 `~/.andops/evidence/<项目>/`（对齐既有一次性域先例 `~/.andops/tmp/<项目>/` 与 localenv 治理面）；压缩 zip（Windows `Compress-Archive` 与 Linux `zip`/`unzip` 双侧原生，不引第三方依赖）；manifest 哈希对**原始字节**而非压缩包（校验语义与「可复核原件」一致）。备选 tar.xz（Windows 侧工具差，弃）。

**D3 预算测量挂治理轮，软线入 defaults**
四分项（runs / raw+manifest / events / changes-archive）软线值进 `agents-defaults.yaml` `volume` 段；测量脚本输出 JSON 分项（字节 / 件数 / 30 天净增），治理轮报告模板新小节承载，超线处置 = 经台账 `append` 记一条观察事件（软依赖 `ledger-event-store`，未就绪期直写 + 记因）。备选独立 cron（无常驻面，弃——与 D-19 会话回收触发同属「触发面」问题，不在本件展开）。

**D4 红线条款落点**
「[禁止] 以历史重写冒充瘦身；瘦身只作用于增长面与工作区」写入治理侧标准（`governance-standards.md` 治理纪律段），`AGENTS-deploy.md` 以指针引用——正文单一权威在治理标准（跨能力产物规则归随包标准的镜像判据不成立：治理线三 skill 共用，归 `_shared` references）。

**D5 闭集文本基线约束**
`AGENTS-test.md:120` 现被 reclaim 批次占用：本 change 不碰该文件；闭集修订（「raw 按本契约外置留 manifest」一句）列为协调任务，在 reclaim 归档后的基线上以独立小提交落（或由 F-105 同批承载）。

**D6 存量迁移守恒**
41 件逐件：zip 外置 → 解压回读 sha256 对拍原文件 → manifest 登记 → `git rm` 原件。守恒断言：41/41 哈希相等、manifest 行数相等、`dev-notes/raw/` 仅剩 manifest。任一失配即停（不静默跳过）。

## Risks / Trade-offs

- [外置件单机丢失] → manifest sha256 可对备份校验；外置根纳入 `and-localenv-clean` deny-list（tasks 4.2）；跨机备份属本机治理（Non-Goal）。
- [外置后「证据在仓内」直觉失效] → manifest 行内含原仓内路径与采集轮次，审计链（报告 → 路径 → manifest → 外置件哈希）四跳可走。
- [zip 完整性弱于分片校验] → 哈希对原始字节，解压回读校验入迁移与收证两处流程。
- [与 F-105 同文件小节冲突] → verify-standards §7.1 改动最小化（外置为独立小步），tasks 显式协调注记；F-105 派发时其取数会看到本批在途承接。
- [软线超线处置无强制力] → 本即为裁决（软监控先行）；硬门禁数据积累后另评。

## Migration Plan

1. 契约 + 脚本先行（本树开发，fixture 演练）。
2. 存量 41 件迁出（守恒断言绿后单提交：manifest + `git rm`）。
3. 收证侧外置步接线（verify-standards §7.1 小步 + 收证钩子）。
4. 预算段 + 治理报告小节（下一治理轮即产第一份测量）。
5. 回滚：git 层面逐提交回退；外置件不受影响（可重入仓）。

## Open Questions

（无——落点、格式、守恒判据均已定案；闭集文本基线时点为外部依赖，已按 D5 列协调任务。）
