# Tasks

> **上游引用**：本 change 属**框架内部机制对齐**（机器域值的来源与传递），不细化自愿景 / 架构 / 技术方案层；缺层显式标注为「不适用」。
> **文档影响**：产出 `skills/and-machine-manage/references/machine-standards.md` 的键集表述与 `norms/agents-defaults.yaml` 的段注释；无独立用户文档。

## 1. A1 默认值集中（`agents-defaults.yaml` 新增 `machine:` 段）

- [x] 1.1 清点机器域内置默认值的**完整清单**（`grep '\$\{[A-Z0-9_]+:-'` 于 `skills/and-machine-manage/**`——**模式必须含数字**，否则漏 `K8S_VERSION` 一类），逐一记录键名与现值；验证：清单覆盖全部 **19 个脚本**（12 `provision/*` + `lib/*` + `checks/check.sh` + `act/act.sh` + `observe/observe.sh`），实测 **150 处命中 / 57 个变量名 / 42 项可迭代默认值**，且 `FL_IRREVERSIBLE_OPS` / `FL_DESTRUCTIVE_OPS` / `AM_*` / `HOST` / `HAS_SECRETS` / 局部变量被**显式排除并记原因**（护栏 / 调用态 / 机制常量，非默认值）
- [x] 1.2 在 `norms/agents-defaults.yaml` 新增顶层 `machine:` 段，**按 design D7 分类判据取 A–D 四类（实测 42 项）并分节**（images / versions / dirs / net / thresholds）：**A 画像**（`ssh_user` / `registry_port` / `registry_ui_port` / `cache_dir` / `registry_data_dir` / `local_path_dir` / `andops_home` / `containerd_endpoint` / `buildkitd_addr` / `node_ip` / `server_ip` / `deploy_key_path` / `monitor_ns` / `grafana_datasource_url` / `grafana_dashboards_dir` / `dashboards_dir` / `arch` / `proxy_enable` / `pod_subnet` / `service_cidr`）、**B 版本与镜像引用**（`k8s` / `calico` / `helm` / `buildkit` / `local_path_provisioner` / `ingress_controller_tag` / `ingress_webhook_tag` / `ingress` / `ksm` / `sandbox_version` / `registry_image` / `registry_ui_image`）、**C 阈值与策略**（`clock_offset_threshold` / `journal_max_use` / `buildkit_gc.{max_size,keep_days,reserved_space}`）、**D 出网解析与加速源**（`dns_servers` / `netprep_dns_fallback` / `netprep_probe_domain` / `netprep_netplan_file` / `dns_fallback` / `dns_probe_domain` / `gh_mirror` / `docker_mirror` / `k8s_image_mirror`）；验证：键名 snake_case、值与 1.1 清单逐一对应、不含 1.1 排除项、四类分节齐备
- [x] 1.3 补 `agents-defaults.yaml` 的段注释，说明 `machine:` 段用途与「项目以自身机器声明面为准」的关系；验证：注释不与 `layout` / `toolchain` 段注释重复表述
- [x] 1.4 核对 `agents-defaults.yaml` 的元数据字段；验证：若该文件带「最后更新 / 版本」则两者成对更新且无重复行，或确认该文件确无元数据字段

## 2. A2 单一来源的读取（机制甲）

- [x] 2.1 **编写测试**：供给脚本在版本键缺失时非零退出并给出可操作提示——**覆盖 B 类版本 / 镜像字面量的全清单**（`K8S_VERSION` / `CALICO_VERSION` / `HELM_VERSION` / `BUILDKIT_VERSION` / `LPP_VERSION` / `INGRESS_CONTROLLER_TAG` / `INGRESS_WEBHOOK_TAG` / `INGRESS_VERSION` / `KSM_VERSION` / `REGISTRY_IMAGE` / `REGISTRY_UI_IMAGE`；`SANDBOX_VERSION` 为空默认，不适用）；验证：测试置于 `skills/and-machine-manage/tests/`，逐键断言退出码非零与提示文本含键名
- [x] 2.2 **实现代码**：**全部 12 个 `provision/*` 脚本**删除内置版本 / 镜像默认，缺失即 `die`；验证：2.1 通过；`grep '\$\{[A-Z0-9_]+:-'` 确认 B 类字面量不再出现于 `scripts/provision/**`
- [x] 2.3 **实现代码**：`scripts/lib/common.sh` 不再为版本提供兜底值，改为把已注入的机器域值统一导出（供后续步骤与 payload 使用）；验证：`common.sh` 内与 `versions.*` 对应的变量无 `${X:-…}` 形式；导出清单与 1.2 的段结构一致

## 3. A3 覆盖必达守卫

- [x] 3.1 **编写测试**：`am_pipe_payload` 合成的 env 前缀包含全部机器域落点键（`LOCAL_PATH_DIR` / `CACHE_DIR` / `REGISTRY_DATA_DIR` / `ANDOPS_HOME` / `STORAGE_CLASS`）；验证：断言合成结果中的 export 清单含上述键
- [x] 3.2 **编写测试**：守卫在落点键**缺失**时 fail-safe（判为判据不可得并拒绝），不回落内置值；验证：`skills/and-machine-manage/tests/floor.test.sh` 增例，断言拒绝结果与原因文本
- [x] 3.3 **实现代码**：**两个转发点**均补全机器域键——`am_pipe_payload` 的调用处（`act.sh:119` / `check.sh:115` / `observe.sh:133`）**与** `provision/provision.sh:100-103` 的 `AM_EXPORT`；验证：3.1 通过且 3.6 通过；[禁止] 只补其中一处
- [x] 3.4 **实现代码**：删除 `scripts/lib/floor.lib.sh` 与 `scripts/lib/floor-set.sh` 中重复的默认副本，改为 fail-safe 判定；验证：3.2 通过；`grep` 确认 `/opt/local-path-provisioner` / `/var/cache/andops-prep` / `/srv/registry` 不再出现于 `floor*.sh`
- [x] 3.5 **实现代码**：宿主侧与目标机侧对同一键取同一值；验证：以 `LOCAL_PATH_DIR` 的机器面覆盖值为例，断言两侧取值一致（推演或测试记录）
- [x] 3.6 **实现代码**：`provision/provision.sh` 的 `AM_EXPORT` 补全机器域键（现状只转 11 项：`NODE_IP` / `REGISTRY` / `ARCH` / `K8S_VERSION` / `HELM_VERSION` / `MONITOR` / `PROXY_ENABLE` / `PROXY` / `DNS_SERVERS` / `BUILD_HOST` / `HAS_SECRETS`）；验证：断言 `LOCAL_PATH_DIR` / `CACHE_DIR` / `STORAGE_CLASS` / `REGISTRY_DATA_DIR` 出现在 `AM_EXPORT` 中

## 4. A4 StorageClass 归机器面

- [x] 4.1 **编写测试**：StorageClass 就绪检查按**声明名**探测（声明非 `local-path` 时不因名称 FAIL）；验证：`scripts/checks/check.sh` 相关用例断言探测对象来自声明
- [x] 4.2 **实现代码**：新增机器面 `STORAGE_CLASS` 读取（默认取 `agents-defaults.yaml.machine.storage_class`）；`scripts/checks/check.sh` 与 `scripts/provision/configure-k8s.sh` 改读该声明；验证：4.1 通过；`grep` 确认两处不再硬编码 `local-path`

## 5. A5 / A6 规范与文档

- [x] 5.1 **实现代码（文档）**：`references/machine-standards.md` 补机器面键集与「机器域默认值落点 = `agents-defaults.yaml.machine`」；验证：文件含键集清单与落点表述，且与 1.2 的段结构一致
- [x] 5.2 **实现代码（文档）**：spec delta 与 `machine-standards.md` 的口径一致（spec 不内联数值）；验证：`openspec/changes/align-machine-domain-value-flow/specs/and-machine-manage/spec.md` 中无具体数值，`machine-standards.md` 不含要求"spec 内联"的表述

## 6. 同步与集成验收

- [x] 6.1 同步自装副本 `skills/**` → `.opencode/skills/**`；验证：`python3 skills/_shared/tests/check_skill_copy_sync.py` exit 0
- [x] 6.2 运行 `python3 skills/_shared/tests/check_norms.py .`；验证：exit 0
- [x] 6.3 运行 `python3 skills/_shared/tests/check_declaration_keys.py`；验证：exit 0（无新增空头键）
- [x] 6.4 运行 `openspec validate align-machine-domain-value-flow`；验证：无错误
- [x] 6.5 复核残留；验证：机器域版本字面量与落点默认值不再出现在 `skills/and-machine-manage/**`（`machine:` 段引用处除外）与 spec 正文；残留为 0 或逐条记明保留原因；并复核 `REGISTRY_UI_IMAGE` 的 `:latest` **已登记为独立缺陷且未被本 change 顺手改动**
- [x] 6.6 复核与 `align-machine-image-reclaim-guard` 无重叠；验证：两 change 触及的文件清单不相交，或在验收记录中记明交集与处置
