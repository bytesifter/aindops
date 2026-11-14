# 迭代需求：retire-fallback-evidence-face

- 分支：feature/retire-fallback-evidence-face
- 批次：2026.11.14

## 需求清单

- R-1 拆除根 `dev-notes/test-reports/` 回落收容：测试证据落点从三类收敛为两类（迭代内 `test-reports/` ∪ governance 档案袋 `evidence/`），门禁寻址面收窄为迭代内单路径，入口缺迭代目录默认拒跑并报「缺迭代目录」（两条合法路径：建迭代目录 / 显式 `EV_ROOT` 沙箱）（F-04）。
- R-2 运行日志退出证据留档闭集：runs 归档白名单不再复制 `suites.log`，checks 归档不再落 `*.log`，闭集 = `junit.xml` / `rc.txt` / `suites.rc` / `summary.json`（F-32）。
- R-3 存量数据迁移守恒：根批次历史原件（runs 14 件）`git mv` 归位对应迭代目录，无独立信息件（latest 9 件 + 159 个忽略日志）对照表留痕后清除，`dev-notes/test-reports/` 目录消失。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P2 | F-04（33 [2,2,0,1,4]）：立法自相矛盾（收容目录 ↔ 不开常设收容），机制已无活的成因与消费者 |
| R-2 | P1 | F-32（57 [2,5,1,2,5]）：159 个日志约 900 KB 三面不可见累积，证据产物与留痕产物身份错配 |
| R-3 | P1 | F-04 / F-32 的存量清偿面；迁移方法沿用 `2026.11.08-converge-dev-notes-strata` 先例 |

## 判据摘要

- R-1：契约 (6)/(6d-a)/(6d-b) 反转断言（默认拒跑 + 根面不落盘）；(14-d)/(14-f) 半显式 / 全缺省拒跑；checker 单测「根面证据不再被寻址」；规范五面（AGENTS-test / AGENTS-docs / agents-defaults / config.yaml / dev-notes README）与随包、模板全部改迭代内口径。
- R-2：契约 (11-g) runs 归档不含 `*.log` 且含闭集四件。
- R-3：搬移前后文件数与字节数守恒、逐件哈希一致、无同名碰撞；映射清单与守恒记录落本迭代 `test-reports/`。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
