> 上游引用完整性（`./norms/AGENTS-project.md` §6.3）：本 change 属**能力配置实例增补档**（无新技术方案层，显式标注「该层不存在」）；上游 = 机器域标准 §4.3（出网事实）/ §4.5（镜像本地化唯一来源）/ §三（缺省值权威）、`./AGENTS.md` §六.5（defaults 分离）、`./norms/AGENTS-deploy.md` §九（机器声明面），无缺层。

# Tasks：ghcr 镜像源加速

## 1. 迭代自举（前置）

- [ ] 1.1 迭代目录自举：落 `dev-notes/feature/2026.11.13-add-ghcr-mirror-acceleration/`（README 页脚身份锚 + requirements / design / test-plan 三件套；test-plan 表态按本轮改动面：unit needed——shell 守卫 TDD；systest / e2e 按本轮零集群与零入口改动面表态）；验证：`python skills/_shared/worktree_merge_check.py --dir <本 worktree>` 的 `docs_triad` 全 ok
- [ ] 1.2 提交 openspec 工件（proposal / design / tasks / `.openspec.yaml`）至本分支（落地即提交）；验证：`git status` 干净，diff 仅含本 change 自有工件

## 2. 镜像源缺省值实测定值（前置证据）

- [ ] 2.1 在 115 对候选源（`ghcr.m.daocloud.io` / `ghcr.nju.edu.cn`）各做一次 blob 级实测：同层 blob 拉取计时 + 二次拉取（缓存命中）对比，证据与结论落迭代 `dev-notes/`（文档更新）；验证：实测记录含两条链路数据与选型结论（判据 = design D3），`ghcr_mirror` 缺省值得以确定

## 3. 供给链实现（TDD）

- [ ] 3.1 先写守卫测试（先红）：新增 `skills/and-machine-manage/tests/runtime-ghcr-mirror.test.sh`——断言 `configure-runtime.sh` 含 `ghcr.io` certs.d 段（形态 = `server = "https://ghcr.io"` + `[host."${GHCR_MIRROR}"]` 且 capabilities 含 pull/resolve）、`common.sh` 的 `AM_MACHINE_ENV_KEYS` 含 `GHCR_MIRROR`、`agents-defaults.yaml` machine 段含 `ghcr_mirror` 键；验证：新守卫三处断言全失败（现状均缺）
- [ ] 3.2 实现声明链三处（3.1 转绿）：`agents-defaults.yaml` machine 段「出网解析与加速源」小节增 `ghcr_mirror`（值 = 2.1 结论）、`common.sh` 转发清单增 `GHCR_MIRROR`、`configure-runtime.sh` certs.d 段增 `ghcr.io/hosts.toml`（形态同 docker.io 先例）；验证：3.1 守卫转绿 + 机器域既有 shell 测试套件零回归
- [ ] 3.3 实现声明面事实注释：`.dsh/machines/115.env` 出网段补注释（ghcr 直连慢、加速源可用、`PROXY_ENABLE` 维持 `off`）；验证：and-env-ready 配置面 C2 对 `115.env` 过校验（退役键不出现、必填键齐）

## 4. 集成核验与文档影响

- [ ] 4.1 集成核验：机器域 shell 守卫套件 + `python skills/_shared/tests/check_skill_contracts.py` 退出码 0 + `openspec validate add-ghcr-mirror-acceleration --type change --strict` 退出码 0；验证：三条命令退出码均 0，输出留痕
- [ ] 4.2 文档影响评估（文档更新）：核对机器域标准 §三 / §4.3 与 `cli/README.md` 是否需为 `ghcr_mirror` 补指针或契约段——缺省权威已被 §三 覆盖则落豁免声明，有缺口即小改；验证：豁免声明或文档 diff 落迭代 `dev-notes/`

## Workflow follow-up

- 实施完成后按 and-feature-qualify 准出（分层测试证据回传迭代 `test-reports/` + 验证报告留痕），再经 and-feature-admit 收口合并。
- 生效路径（操作指派，非任务）：目标机经 `machine.sh provision --only ensure-runtime --machine 115` 重收 runtime 段后生效；应用镜像本体补齐（toolhive 第三方本地化）仍归入口第三方段，机器域不代生产。
