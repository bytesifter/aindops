# Tasks

## 1. manifest 契约与外置工具

- [ ] 1.1 manifest 契约落 `skills/_shared/references/`（行 schema / 哈希口径 = 原始字节 / 外置根布局 `~/.andops/evidence/<项目>/`，design D1-D2）；验证：契约文件在位，字段与示例经单测断言
- [ ] 1.2 外置工具脚本：raw 原始件 → zip 外置 → 解压回读 sha256 对拍 → manifest 追加（幂等键 path+round）；验证：fixture 件全流程单测，哈希失配即停用例
- [ ] 1.3 外置根保护接线：`and-localenv-clean` deny-list 增 `~/.andops/evidence/` 条目；验证：deny-list 文件在位，clean 干跑确认不触及该根

## 2. 收证侧接线

- [ ] 2.1 `verify-standards.md` §7.1 增 raw 外置小步（收证回传后原始件外置 + manifest 登记，仓内不落原件）——**协调注记：与 F-105（wire-qualify-static-runs-return，未派发）同文件不同小节，本任务改动最小化为独立小步**；验证：标准文本在位、SKILL 契约守卫 rc=0
- [ ] 2.2 收证流程钩子（qualify 收证动作或 `_shared` 证据工具）调用 1.2 工具；验证：fixture 收证演练，manifest 新行与外置件在位、仓内工作区无 raw 原件

## 3. 存量迁出

- [ ] 3.1 存量 41 件迁移：逐件外置 + 守恒（41/41 哈希对拍）+ manifest 登记 + `git rm`（design D6，任一失配即停）；验证：守恒脚本输出 41/41、`dev-notes/raw/` 仅剩 manifest、单提交入库
- [ ] 3.2 迁移留痕：迁移清单（逐件路径 / 哈希 / 外置位）入本迭代 test-reports；验证：清单件数 = 41、抽查 3 件外置件哈希复算一致

## 4. 预算测量与红线

- [ ] 4.1 `agents-defaults.yaml` 增 `volume` 段（runs / raw+manifest / events / changes-archive 四分项软线值）+ 测量脚本（字节 / 件数 / 30 天净增，JSON 输出）；验证：测量脚本对当前仓输出全分项，defaults 值经 checker 语法校验
- [ ] 4.2 治理报告模板（`governance-report.md`）增「体积预算」小节（挂接既有报告契约）+ 超线记台账路径（`ledger append` 软依赖，未就绪期直写 + 记因）；验证：模板小节与契约小节编号一致、演练一次测量入报告快照
- [ ] 4.3 红线条款落 `governance-standards.md`（[禁止] 历史重写冒充瘦身，design D4）+ `AGENTS-deploy.md` 指针；验证：正文单一权威可检索、指针符合跨体系引用白名单、`check_norms.py` rc=0
- [ ] 4.4 闭集文本基线协调（design D5）：reclaim 批次归档后，在最新 `AGENTS-test.md` 基线补「raw 按外置契约留 manifest」一句（独立小提交）；验证：提交在 reclaim 合并之后、diff 仅该句、`check_norms.py` rc=0

## 5. 集成验证

- [ ] 5.1 全链回归：外置工具 + 迁移守恒 + 测量脚本单测 + `check_skill_contracts.py` + `check_norms.py` 全绿；验证：命令序列 rc=0 留痕
- [ ] 5.2 下一治理轮实测：预算小节产出第一份四分项测量，超线处置路径走通（或记「全部线下」）；验证：治理报告分项与脚本输出一致

## Workflow follow-up

- 同树实施顺序：与 `ledger-event-store` 并行无冲突；4.4 闭集基线任务等待 reclaim 批次归档。
- F-105 派发时由取数面看到本批在途承接，按协调注记对齐 §7.1。
- 归档（admit）后按承接关闭复核 D-26 行（经台账写通道，resolution 引用预算分项首份测量）。
