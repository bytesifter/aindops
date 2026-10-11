# Tasks

## 1. 规范「镜像与出网」

- [x] 1.1 `norms/AGENTS-deploy.md` 新增「镜像与出网」节：写两条款不变量（**镜像依赖** = 硬不变量，初始化后只指向本地 registry；**构建期包依赖** = 加速源策略，[禁止] 默认官方源）、边界（[禁止] 约束应用业务出网）、归属（机器半归 `and-machine`、应用半归入口）与**结果型判据**。验证：节内含两条不变量、边界句与判据；无机制级措辞（不提具体脚本名）
- [x] 1.2 `norms/AGENTS-deploy.md` `§三` 入口契约扩：`warm` [必须]覆盖**镜像清单全集**（构建 base + 运行期镜像）；就绪面 [必须]可判「本地 registry ⊇ 清单」。验证：`§三` 动词表含上述两条义务
- [x] 1.3 `norms/AGENTS-code.md` 补各生态镜像源取值（Python/Go/TS/npm 与通用出网），把「镜像优先只覆盖 Java」提为通用策略。验证：各语言小节含镜像源条目；通用节含出网策略
- [x] 1.4 `norms/AGENTS-deploy.md` 定义**项目级声明 `deploy/project.yaml`**：位置 / 名 / 格式（YAML）/ 键（首键 = 镜像命名空间）/ 消费者；并写明「与已删 `deploy/.env` 不同 scope」。验证：节内含该声明的四要素与「非第二配置源」说明
- [x] 1.5 规范加「镜像引用 [必须] 不可变 tag（[禁止] `latest` / 浮动 tag）」义务（保「清单可复现」）。验证：规范节含该义务
- [x] 1.6 规范加「变更镜像源 / 加速源 [必须] 连带重锁（如 `uv.lock` 的 `source.registry`）」义务。验证：规范节含该义务
- [x] 1.7 运行 `python skills/_shared/tests/check_norms.py`。验证：退出码 0

## 2. `and-machine`：运行期 + 构建期镜像本地化

- [x] 2.1 `scripts/provision/configure-runtime.sh`：写 containerd 配置时将 `sandbox_image` 改写为 `<REGISTRY>/<规范路径>`（tag 与 kubeadm 清单对齐）。验证：`bash -n` 通过；`grep sandbox_image` 命中改写
- [x] 2.2 `scripts/provision/configure-k8s.sh`：`IMAGE_REPOSITORY` 由 `${REGISTRY}/${REGISTRY_REPO}` 改为 `${REGISTRY}`（本地名 = `<REGISTRY>/<规范路径>`）。验证：`bash -n` 通过；seed 目标与 `kubeadm imageRepository` 均为 `<REGISTRY>`
- [x] 2.3 退役 `REGISTRY_REPO`：`lib/baseline.env`、`lib/common.sh`、`references/machine-standards.md` §三 C、`SKILL.md` 去该键。验证：`grep -r REGISTRY_REPO skills/and-machine` 为空（历史归档除外）
- [x] 2.4 `scripts/provision/configure-buildkit.sh`：写 `buildkitd.toml` 时加 `[registry."<REGISTRY>"]` + `http = true`（自建 registry 为 plain HTTP）。验证：`bash -n` 通过；`grep -E 'registry\."|http'` 命中；对 101 生效后构建期 `FROM <REGISTRY>/…` 不再按 HTTPS 失败
- [x] 2.5 `references/machine-standards.md` 补三条行为：运行期镜像本地化供给 · 构建期镜像本地化供给 · CRI 沙箱镜像本地化。验证：标准文本含三行为且与 `specs/and-machine` delta 一致
- [x] 2.6 `.opencode/skills/and-machine/**` 副本同步。验证：`check_skill_copy_sync.py` 退出码 0

## 3. CLI：机器指针唯一

- [x] 3.1 `cli/templates/andops.yaml.template` 去 `active`（含注释说明机器指针归 `machines/active`）。验证：模板无 `active` 键；`and init` 到临时目录生成的 `andops.yaml` 无 `active`
- [x] 3.2 若 `cli/src/opencode.ts`（`deployDeclaration` / `deployMachinesFace`）依赖 `active`，同步调整。验证：`cd cli && bun test`（或既有单测）通过

## 4. 集成验证

- [x] 4.1 全仓检索无 `REGISTRY_REPO` 残留（历史归档 / dev-notes 除外）。验证：检索为空。**备注**：本 change 操作面（`skills/and-machine`、`.opencode/skills/and-machine`、`.opencode/machines/101.env`、`norms/`、`cli/`）已清空；余下仅 `skills/and-doctor` 与 `.opencode/skills/and-doctor` 的机器键 schema，按 design「`and-doctor` 重画不属本 change」归 change `recast-and-doctor-into-and-readiness` 2.4。
- [x] 4.2 运行 `python skills/_shared/tests/check_norms.py` 与 `check_skill_copy_sync.py`。验证：均退出码 0
- [x] 4.3 对 101 只读校验：`machine.sh --help` 无 `REGISTRY_REPO`；`check.sh` 就绪判定通过（不触发写）。验证：命令输出符合预期且无写动作
- [x] 4.4 `openspec validate align-image-supply-and-config-declaration --strict`。验证：退出码 0
