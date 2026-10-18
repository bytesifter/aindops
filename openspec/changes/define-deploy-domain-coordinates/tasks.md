# Tasks

## 0. 前置

- [x] 0.1 确认两处 in-progress change（`extend-machine-observability-and-cpu-cap`、`upgrade-buildkit-and-realign-gc-policy`）对 `machine-standards.md` / `check.sh` 的改动已合并或已 rebase，并记录当前 §4.11 / §4.12 编号；验证：`git status --short` 无冲突标记，`Select-String -Path skills\and-machine-manage\references\machine-standards.md -Pattern "### 4\.1[12]"` 输出编号现状

## 1. 坐标系落地（规范）

- [x] 1.1 `norms/AGENTS-deploy.md` 标题改为「开发/测试机部署域规范」，§一 增 D5 保障边界表，并写明「`deploy` 指部署域，不是仅指 `deploy.sh`」；验证：标题含「部署域」，§一 表含主机 / 平台服务 / 环境 / 应用四行，且有一句显式范围声明
- [x] 1.2 `norms/AGENTS-deploy.md` §二 增 D1 五层表与 D2 写权域表；验证：五层名齐（主机 / 平台服务 / 项目 / 环境 / 应用），D2 表注明「机器域覆盖主机 + 平台服务，不是层」
- [x] 1.3 `norms/AGENTS-deploy.md` §九 增 D4 参数来源表，并把第二刀「双方都出现 → 两侧各自定义」限定为非机器作用域键；验证：表中 `BASE_DOMAIN` / `HOST` 归「机器事实」，§九 正文含「机器作用域键不适用双方各自定义」
- [x] 1.4 `norms/AGENTS-glossary.md` 增 D1–D5 五条指针词条；验证：每条只有「术语 → 权威文件 §锚」而无定义正文，`python skills/_shared/tests/check_norms.py .` 通过

## 2. #3 DNS 范围收口

- [x] 2.1 `norms/AGENTS-deploy.md` §4.1 把「解析结果」移出就绪面：`*.<基域名>` 的**配置**归机器供给，解析结果作 advisory；验证：§4.1 含「配置在界内、解析结果在界外」，且不再写「其结果必须可被机器就绪面判定」
- [x] 2.2 `skills/and-machine-manage/references/machine-standards.md` §三 第 31 行与 §4.10 同步为「配置供给 + 判据为配置内容一致」；验证：`Select-String -Pattern "解析结果|advisory|配置内容"` 命中两处，且 §4.10 不再把解析成功当就绪条件
- [x] 2.3 `skills/and-machine-manage/scripts/lib/addressing.lib.sh` 的 `addressing_ready` 改为只比对配置内容（含 `*.<基域名>` → `HOST`），`addressing_probe_resolves` 只输出 advisory、不参与退出码；验证：`bash skills/and-machine-manage/tests/addressing.test.sh` 通过，新增用例覆盖「配置对 + 解析失败 → PASS」
- [x] 2.4 `skills/and-machine-manage/scripts/checks/check.sh` 保持调用 `addressing_ready`，advisory 行单独输出；验证：用离线 fixture 机器目录运行 `check.sh --json`，配置对但探测失败时退出 0 且含 advisory 文本
- [x] 2.5 `skills/and-machine-manage/tests/addressing.test.sh` 增三类断言：配置含 `*.<base>` → `HOST` 为 PASS；配置缺为 FAIL；探测失败不改变 PASS；验证：测试脚本运行通过并打印三类用例

## 3. #1 配置归属收口

- [x] 3.1 `skills/and-env-ready/references/readiness-standards.md` §四 补「入口需要的机器事实经运行时参数接收」一句，保持「`deploy/envs/` 禁机器作用域键」；验证：§四 同时含「禁混入」与「运行时参数接收」，且 `BASE_DOMAIN` 归机器声明面
- [x] 3.2 `skills/and-env-ready/scripts/checks/check.sh` 配置面增判：`deploy/envs/` 出现 `BASE_DOMAIN` / `HOST` 判红（错位），机器声明面缺 `BASE_DOMAIN` 且启用外部入口时判红；验证：fixture 双侧声明时输出 FAIL 且原因指向错位键
- [x] 3.3 `docs/ops-skills-manual.md` 与 `docs/architecture/README.md` 的归属表述对齐 §九（不复制规则正文，只改指针措辞）；验证：`Select-String -Pattern "双方.*各自定义|机器层"` 不再命中机器作用域键语境

## 4. #2 读面契约

- [x] 4.1 `norms/AGENTS-deploy.md` §三 为 `check --json` 增三键表（`overall` / `reason` / `host`）与一致性约束（`overall` 与退出码一致、fail 时 `reason` 非空、启用外部入口时 `host` 必现）；验证：§三 表存在且含三键类型 / 出现条件 / 约束
- [x] 4.2 `skills/and-env-ready/scripts/checks/check.sh` 消费 `reason` 与 `host`，缺 `overall` 仍按「入口未产出就绪读面」SKIP；验证：fixture 分别输入 pass / fail / 缺 `overall` / 非法 JSON，输出依次为 PASS / FAIL / SKIP / SKIP
- [x] 4.3 新增 `skills/and-env-ready/tests/read-face-contract.test.sh` 覆盖 4.2 的四种输入；验证：`bash skills/and-env-ready/tests/read-face-contract.test.sh` 通过

## 5. 术语清词与副本同步

- [x] 5.1 全仓把「机器层」改为「机器声明面」（归档 change 不改，避免篡改历史）；验证：`Get-ChildItem -Recurse -Include *.md,*.sh,*.yaml | Select-String "机器层"` 只剩 `openspec/changes/archive/` 命中
- [x] 5.2 `.opencode/skills/` 下与本次改动对应的副本同步；验证：`git diff --no-index skills/<name> .opencode/skills/<name>` 无差异（或副本按分发工具重新生成）
- [x] 5.3 `docs/roadmap.md`、`docs/architecture/README.md`、`docs/ops-skills-manual.md` 的「机器层指针」改为「机器声明面」；验证：`Select-String -Pattern "机器层"` 在 `docs/` 下无命中

## 6. 集成验证与承接

- [x] 6.1 运行 `openspec validate define-deploy-domain-coordinates --strict`；验证：退出 0，无 warning
- [x] 6.2 运行规范检查器 `python skills/_shared/tests/check_norms.py .`；验证：退出 0
- [x] 6.3 运行机器与就绪面测试 `bash skills/and-machine-manage/tests/addressing.test.sh` 与 `bash skills/and-env-ready/tests/read-face-contract.test.sh`；验证：两者均退出 0
- [x] 6.4 在 `design.md` 或本文件追加下游承接清单（`myagent` / `mynewapi` 的 `check --json` 补 `overall` / `reason` / `host`），不修改下游代码；验证：清单含三键、判定方式与「未补前消费方 SKIP」的说明

## Workflow follow-up

- 评审通过后归档 change，确认 `openspec/specs/and-machine-manage/spec.md` 的 A4 已被 delta 更新。
- 通知下游仓承接 `check --json` 三键；承接前 `and-env-ready` 对缺键入口保持 SKIP。
