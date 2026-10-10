# Tasks

## 1. 规范与共享块

- [x] 1.1 改 `norms/AGENTS-deploy.md`：§二分工去"基础镜像"、明确"应用制品生产/清理归应用侧（经入口）"、补"机器↔应用跨域只传只读信息"；§六基线同步；§八清理归属补应用制品清理；更新「最后更新」与「版本」。验证：全文无"基础镜像"作为机器供给项；三段分工表述自洽；版本号已递增
- [x] 1.2 改 `norms/AGENTS-glossary.md`：机器域定义去"基础镜像"。验证：grep 机器域条目不再含"基础镜像"
- [x] 1.3 改 `skills/_shared/references/safety-redlines.md`：§二机器供给去"基础镜像"、明确应用制品清理经入口归看管；§五 `and-tidy` 写范围加"应用制品（经入口）"；更新版本与最后更新。验证：三件套引用点无冲突；[禁止] 直连集群/registry 的措辞保留
- [x] 1.4 改 `skills/_shared/templates/governance-report.md`：新增「应用制品 / 缓存占用（建议清理 · 人工确认）」节，并在「版本记录」登记。验证：模板含该节且与「环境回收」节并列；版本记录新增一行
- [x] 1.5 新增 `dev-notes/requirements/relocate-app-artifacts-out-of-machine/README.md`（迭代需求说明，含外仓承接项）。验证：文件存在；内容与 proposal/design 不冲突

## 2. 机器 skill（`and-machine`）

- [x] 2.1 改 `skills/and-machine/scripts/lib/baseline.env`：删 `BASE_IMAGES`；`am_baseline_repos` / `am_baseline_images` 只遍历 `DEPLOY_IMAGES`；更新头注释。验证：`bash -n` 通过；grep 无 `BASE_IMAGES` 残留
- [x] 2.2 删 `skills/and-machine/scripts/provision/prepare-base-images.sh`；改 `provision/provision.sh` 的 prepare 段步列表去掉该步。验证：文件不存在；`provision.sh` 步列表无 `prepare-base-images`
- [x] 2.3 改 `skills/and-machine/scripts/provision/configure-runtime.sh` 与 `prepare-runtime.sh`：删"构建基础镜像源域 → 本地 registry"的 mirror 派生；保留 registry 载体与 insecure 信任、通用 `docker.io` 加速；更新头注释。验证：grep 无 `docker.m.daocloud.io` 作为基础镜像源域；`bash -n` 通过
- [x] 2.4 改 `skills/and-machine/scripts/reclaim/purge.sh`：收窄为**只清二进制缓存**，删"非基线命名空间镜像删除"两段；改 `scripts/reclaim/orphans.sh` 口径（撤销"有 tag 非基线镜像归 purge"表述，明确应用镜像清理归应用侧）。验证：`bash -n` 通过；purge 不再遍历 registry 命名空间；orphans 注释与实现一致
- [x] 2.5 同步措辞：`scripts/machine.sh`（用法/制品销毁靶子）、`references/machine-standards.md`（§二能力面、§4.3 制品销毁行、§五）、`SKILL.md`（description、义务、脚本表、边界）。验证：grep 机器 skill 目录无"基础镜像"；"制品销毁"描述=只清机器自证制品缓存
- [x] 2.6 同步 `.opencode/skills/and-machine/**` 与 `.opencode/commands/and-machine.md`（description 与 SKILL 一致）。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 通过

## 3. 应用 skill

- [x] 3.1 改 `skills/and-qualify/`（`SKILL.md` + `references/verify-standards.md`）：加"可选预热驱动（`warm`，入口暴露则构建前驱动；未暴露则跳过记『不适用』）"。验证：文档含该义务与跳过口径
- [x] 3.2 改 `skills/and-admit/`（`SKILL.md` + `references/integration-standards.md`）：同上"可选预热驱动"（master 集成验证部署前）。验证：文档含该义务
- [x] 3.3 改 `skills/and-tidy/`：`SKILL.md`（义务加"应用制品 / 缓存占用分析"，`recycle_scope` 扩"制品"档，红线补经入口）；`references/governance-standards.md`（制品/缓存分析 + 经入口清理 + 人工确认门）。验证：文档含新义务与新 scope；且**不含**预热能力
- [x] 3.4 同步 `.opencode/skills/{and-qualify,and-admit,and-tidy}/**` 副本。验证：`check_skill_copy_sync.py` 通过

## 4. 机器声明面

- [x] 4.1 改 `.opencode/machines/101.env`：`CACHE_DIR` 去项目字面量（中性名）。验证：grep 该文件无 `myagent` 字面量
- [x] 4.2 改 `.opencode/machines/README.md`：键清单补 `CACHE_DIR` / `REGISTRY_DATA_DIR`。验证：键清单与 `provision.sh` 导出键一致

## 5. 集成验证

- [x] 5.1 全仓 grep 校验：机器 skill 内无 `BASE_IMAGES` / "基础镜像" / 基础镜像源域 mirror；无"非基线命名空间即删镜像"逻辑。验证：grep 结果为空（历史归档与 test-reports 除外）
- [x] 5.2 运行规范一致性检查器 `python skills/_shared/tests/check_norms.py` 通过。验证：退出码 0
- [x] 5.3 运行副本同步检查 `python skills/_shared/tests/check_skill_copy_sync.py` 通过（全 skill）。验证：退出码 0
- [x] 5.4 对 101 只读校验：`bash skills/and-machine/scripts/machine.sh --help` 用法不含"基础镜像"；`check.sh` 只读就绪判定仍通过（不触发任何破坏性动作）。验证：命令输出不含基础镜像且无写操作
