# Tasks：align-release-version-line

## 1. 版本语义落规范

- [x] 1.1 改 `norms/AGENTS-project.md` §5.3：发布语义改为「主 = 产品代际 / 次 = 代际内发布 / 补 = 修复」，破坏性变更由契约版本（端口版本、skill 契约版本）承载并给弃用窗，纯库 / SDK 仍按 semver，tag [必须] 为 annotated；文件版本与最后更新同步递增。验证：`python skills/_shared/tests/check_norms.py .` rc=0，且 §5.3 含「产品代际」「契约版本」「annotated」三处关键词。
- [x] 1.2 改根 `AGENTS.md` §六.2：版本字段格式按产物类型分派——规范 / 标准 / skill 文件为文件修订号（x.y），`docs/` 为生效产品版本（x.y.z，语义指针到 `./norms/AGENTS-docs.md` §1.4）；文件版本递增。验证：`check_norms.py .` rc=0，且 §六.2 含两条分派与带 §锚的指针。
- [x] 1.3 改 `norms/AGENTS-docs.md` §1.4：增 docs 页脚规则——写产品版本三段、语义 = 最后一次内容变更所属的发布、打 tag 前 [必须] 刷新本次变更文档页脚、归档文档页脚冻结不回改；文件版本递增。验证：`check_norms.py .` rc=0，且 §1.4 含「最后一次内容变更所属的发布」与「打 tag 前」。
- [x] 1.4 改 `norms/AGENTS-glossary.md`：改写「文档版本 / 发布版本」条目——docs 页脚 = 生效产品版本（指向 §1.4）、发布版本 = tag（指向 §5.3）、规范 / 标准页脚 = 文件修订号；文件版本递增。验证：`check_norms.py .` rc=0，且条目分别带 `§5.3` 与 `§1.4` 锚。

## 2. docs 代际标签与页脚归位

- [x] 2.1 改 `docs/README.md`：标题改「AndOps 1.3 文档地图」、定位句、6 类文档状态列与目录树 / 清单里的状态改 1.3；页脚 `版本` → 1.3.0。验证：`Select-String -Path docs/README.md -Pattern '3\.x'` 零命中；`python skills/_shared/tests/check_docs.py .` rc=0。
- [x] 2.2 改 `docs/charter.md`：§六 表头「3.x 位置」→「1.3 位置」；页脚 `版本` → 1.3.0。验证：文件内 `3\.x` 零命中；页脚为 1.3.0。
- [x] 2.3 改 `docs/architecture/system-model.md`：3 处 3.x → 1.3；§10 以 1.2 / 1.3 重述并注明 1.2 由 tag `1.2.0` 保留；页脚 → 1.3.0。验证：文件内 `3\.x` 零命中；§10 含「1.2」「1.3」「1.2.0」。
- [x] 2.4 改散点四文件：`docs/architecture/technology.md`、`docs/architecture/contracts/report.md`、`docs/technical/mode-system.md`、`docs/user-guide/maintainer.md` 的 3.x → 1.3；四份页脚按 design D2 落位为 1.3.0。验证：四文件内 `3\.x` 零命中；四份页脚均为 1.3.0。
- [x] 2.5 其余 docs 页脚按 design D2 落位：3.0 的其余页面 → 1.3.0；`technical/norm-ownership`、`technical/report-renderer`、`technical/shared-engine`、`user-guide/windows-nginx-frontdoor` → 1.2.0；`getting-started/installation` → 1.0.0；`reference/skill-map` 0.1 → 1.3.0；同步刷新各文件 `最后更新`。验证：统计 docs 页脚分布为 1.3.0 = 27、1.2.0 = 4、1.0.0 = 1，无 3.0 / 3.1 / 2.0 / 2.1 / 1.0 / 0.1 残留，且 docs 全域 `3\.x` 零命中。

## 3. 版本线总表与项目事实

- [x] 3.1 改 `docs/architecture/compatibility.md` §7：扩为四条版本线表（产品：tag + docs 页脚；端口：`deploy/v1` 等；skill 契约：`SKILL.md` frontmatter；CLI：npm 版本）+ 新旧 tag 映射表（`v1.0`→`1.0.0`、`v1.1`→`1.1.0`、`v2.0`→`1.2.0`，注明旧名已删、历史文本按本表解析）；页脚 → 1.3.0。验证：表含四条版本线与三条映射；`check_docs.py .` rc=0。
- [x] 3.2 改 `openspec/config.yaml` 的 `context`：补一行发布版本事实（产品 1.3.0，规则见 `norms/AGENTS-project.md` §5.3，映射见 `docs/architecture/compatibility.md` §7）。验证：`python -c "import yaml;yaml.safe_load(open('openspec/config.yaml',encoding='utf-8'))"` 通过，且 context 命中「1.3.0」。

## 4. tag 重打与旧名清除

- [x] 4.1 建 annotated `1.0.0` / `1.1.0` / `1.2.0`，分别指向 `v1.0` / `v1.1` / `v2.0` 当前解析的提交（message 各记一句发布内容），并推 origin。验证：`git rev-parse "1.0.0^{commit}"` 与 `v1.0^{commit}` 等三条两两一致；`git ls-remote --tags origin` 含三个新名。
- [x] 4.2 删本地旧名，再删 origin 上的 `v1.0` / `v1.1` / `v2.0`；远端删除被拒即停并记录原因，不绕过。验证：`git tag -l` 与 `git ls-remote --tags origin` 均无三个旧名；被拒时报告含远端错误原文。
- [x] 4.3 目标机 bare 仓同步：声明面 `machines/active` 指向的机器若存在 `~/.andops/repos/andops.git`，执行 `git fetch --tags --prune --force` 并以 `git tag -l` 核对；不存在则记「不适用（无 bare 仓）」并附探测命令与输出；非 active 的历史机器另行探测，不可达记未观测。验证：目标机 tag 集合与源仓一致，或报告含不适用原因与探测依据。

## 5. 全量守卫

- [x] 5.1 跑三守卫并留痕：`python skills/_shared/tests/check_norms.py .`、`python skills/_shared/tests/check_docs.py .`、`python skills/_shared/tests/check_skill_contracts.py` 均 rc=0；并对活跃面（排除 `openspec/changes/archive/` 与 `dev-notes/`）确认 `3\.x` 零残留。验证：三条命令 rc=0 且 grep 结果记入验证报告。

## Workflow follow-up

- 合入 master 且集成验证通过后，由人打 annotated `1.3.0`（message 记「1.3 文档定稿」），并按 `docs/architecture/compatibility.md` §7 的版本线表核对。
- 准出、准入与归档由上层状态驱动（change 完成后由治理能力从 `openspec list` 的 `complete` 发现并执行），不在本清单指派。
