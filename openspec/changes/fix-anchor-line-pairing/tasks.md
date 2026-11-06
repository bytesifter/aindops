# Tasks

> 上游引用完整性（`AGENTS-project.md` §6.3）：本 change 属**常规修正（bugfix 档）**——收口套件内部检查器的锚点配对缺陷修复，无新技术方案层，显式标注「该层不存在」；愿景 / 架构层现状即为真（`docs/roadmap.md`、`docs/architecture/` 不承载检查器内部配对实现），无缺层、无同步义务。
> 文档影响（`AGENTS-docs.md` §三）：逐行核对映射表——非 API / 非用户可见特性 / 非配置项 / 非架构调整 / 非愿景 / 非安装部署构建 / 非破坏性 / 非下游契约 / 非技术方案文档变更 / 概念文档同步零触发（上游事实不变）。纯内部工具修复（对外接口与行为契约零变化，判据⑤文本不动）。
> 本文档变更无需更新：检查器内部配对实现修复，映射表全部行不命中（迭代层三方案属 §1.8 产出义务，由任务组 2 承载，不属本映射表）。

## 1. 锚点配对根修（TDD）

- [x] 1.1 编写配对纯函数回归测试（合成行用例，直接调用新纯函数）：复合行 `norm 引用 §a … 非 norms 路径 §八` 中 §a 照常认领、§八 不被误绑；单引用行认领行为不变；多引用行各锚取最近认领者；锚点先于一切引用时跳过；认领成功且锚真缺失仍产出 hit（真阳性保留）。验证：pytest 新用例就位且在实现前运行失败（红——配对函数未实现）
- [x] 1.2 实现边界认领语义（design D1–D4）：提取配对纯函数，`check_norm_refs` 改为消费其结果（行走 / 读树 / 引用基准声明检查保留）；路径 token 保守正则（含 `/` 的路径样 token 构成认领边界，普通代码段不构成）；`AGENTS-x.md` 占位符跳过与「引用不可解析」hit 保留。验证：同批用例全部转绿 + 该测试文件既有用例零回归；对真实树运行 `python skills/_shared/tests/check_verification_pipeline.py` 退出码 0、违规数 0（master 拆行树扫描结果零变化，design D4 回归锁）
- [ ] 1.3 运行 `local_copy_sync.py` 镜像同步装配面（`.opencode/skills/_shared/tests/` 两文件），验证：镜像报告 mirrored≥1 / removed=0，源树与装配副本 SHA256 一致，装配副本随本分支提交入库

## 2. 迭代三方案落盘（先于一切取证——三方案计入代码指纹，design D5）

- [ ] 2.1 建立 `dev-notes/requirements/fix-anchor-line-pairing/README.md`、`dev-notes/proposals/fix-anchor-line-pairing/README.md`、`dev-notes/test-plans/fix-anchor-line-pairing/README.md`（体例照 `wire-plan-stance-assembly` 先例）：需求清单 R-\<n\> 互引、决策摘要对齐 design、test-plans 含机器读表态段 ` ```test-stances `（unit needed——检查器与回归测试为本轮被测面；systest not_needed 带理由——deploy / 声明面 / 运行时契约零改动；e2e not_needed 带理由——入口零改动）。验证：`worktree_merge_check.py` 的 docs_triad 四字段全 ok（R=ok / P=ok / T=ok / 互引=ok）

## Workflow follow-up

- qualify：经 and-feature-qualify 收口本分支（同步主干 → 115 目标机全链取证，unit 证据含新回归用例 @ 最终指纹）。取证前置自检：全部非证据文件（含装配面回写与三方案）提交完毕、`git status` 干净之后才取证。
- admit：经 and-feature-admit 合并（--no-ff）与收口。本分支为独立小分支，与 runner-go 堆叠重生互不阻塞，可随时插队。
- 归档：按归档流程在 master 侧归档本 change（归档前任务全勾 + 套件绿）。
- 回滚：revert 配对语义提交族（实现 + 测试 + 装配面）即恢复 `before[-1]` 旧行为；master 侧拆行缓解与本 change 互不依赖，回滚不产生新误报面。
