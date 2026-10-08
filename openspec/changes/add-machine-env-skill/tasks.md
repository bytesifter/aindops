# Tasks

> 口径已按 **`AGENTS-deploy.md` v2.0**（git 归 skill / runtime 归入口）+ **B 裁决**（环境初始化归 `and-machine`）重定。

## 1. 规范与落点（对齐 v2.0，补机器供给一段）

- [x] 1.1 `norms/AGENTS-deploy.md`（v2.0→v2.1）：§二 分工加"**机器供给归 andops `and-machine`**"、并从"runtime 归入口"清单删【环境初始化】；§六 基线同步去【环境初始化】；版本 2.0→2.1（验证：文件版本为 2.1；§二/§六 不再把环境初始化归入口，且给了机器供给的归属）
- [x] 1.2 `norms/AGENTS-skill.md` 记录**「仅本仓 skill」分发例外**（默认可分发；仅本仓仅 andops 安装/使用）（验证：§二 分发与 §六 落点含该例外）
- [x] 1.3 `norms/AGENTS-glossary.md` 登记新术语：机器域 / 孤儿回收（无主口径）/ 仅本仓 skill（验证：glossary 含三条且各指向权威文件）
- [x] 1.4 `skills/_shared/references/safety-redlines.md §二`：删【环境初始化】、补"**机器供给归 `and-machine`**；[禁止] 三件套管机器供给（直连 kubectl/helm/containerd）"（验证：红线 §二 无"环境初始化归入口"、含机器供给归属）

## 2. 新 skill `and-machine`（机器供给 / 修复 / 回收）

- [x] 2.1 建 `skills/and-machine/SKILL.md`（薄：执行入口 / 入参 / 安全红线 / 义务 / 停止纪律 / 标准驱动 / 反触发 / 协作边界）（验证：`SKILL.md` ≤500 行；frontmatter 含 `name`/`version`/`description`（含反触发）+ `metadata.distribute: false`）
- [x] 2.2 建 `skills/and-machine/references/machine-standards.md`（行为标准：机器供给 / 修复 / 回收四档 + 孤儿回收 / **显式用户输入驱动** / 三段分工与协调顺序）（验证：标准覆盖 proposal 能力面，且声明"仅本仓""显式驱动""孤儿=无主"）
- [x] 2.3 **独立实现**机器脚本（`and-machine` 自带）：编写时**参考** `ops-tools/k8s`（及 `myagent/deploy/env-*`），落 skill 目录下（机器供给 / 修复 / 回收 / 孤儿）（验证：脚本就位于 skill 目录、被 `SKILL.md` 引用；无 `myagent` 私有路径硬编码；只读判定与写动作分离）
- [x] 2.4 机器配置（本项目）：`.opencode/machines/<machine>.env`（非密）+ `<machine>.secrets.env.age` + `.opencode/andops.yaml` 指针 + `.gitignore` 补丁（验证：机器可仅凭**本仓**声明面被识别；密钥不入明文；`machines/` 与忽略规则一致）〔注：存量项目的**值迁移**不在本 change〕
- [x] 2.5 `docs/ops-skills-manual.md` 登记 `and-machine`（执行入口 / 操作对象 / 报告落点 / 仅本仓）（验证：手册含该 skill 条目）

## 3. CLI（仅本仓 skill 支持）

- [x] 3.1 `cli/` 读取 skill 的「仅本仓」标记（= `SKILL.md` frontmatter `metadata.distribute: false`）；`and init`/`and update` 为其**跳过** command 生成与 skill 拷贝（验证：非 andops 项目执行后 `.opencode/` 无该 skill；andops 内可装）
- [x] 3.2 `and update` 反向清理以**可分发清单**为基准（验证：目标项目历史残留副本被清理；命名空间外文件不动）
- [x] 3.3 回归现有 CLI 测试（验证：`cli/` 既有测试全绿）
- [x] 3.4 `.opencode/machines/` 作为**标准声明面**：`and init` 创建 + `and update` backfill + 登记 `.andops-manifest.json`（验证：新项目 init 后有该目录；存量项目 update 后 backfill 到位；清单含该面）

## 4. 契约 spec

- [x] 4.1 校对本 change 的 `specs/and-machine`（指针式）与 `specs/andops-cli`（ADDED+MODIFIED）delta（验证：`openspec validate "add-machine-env-skill"` 通过；MODIFIED 块与主 spec 对应 requirement 头名一致）

## 5. 101 首验（验收）

- [x] 5.1 对 101 执行**机器供给 / 修复**（制品齐备 → 集群重建 → 自启保证 → 就绪判定）（验证：节点 Ready、默认 StorageClass 存在、本地 registry 可达；重启后自动恢复）
- [x] 5.2 对 101 执行**孤儿回收**（显式触发）（验证：无主 ns / PVC 宿主目录 / 孤儿镜像清零；基线对象保留）
- [x] 5.3 产出首验证据（修复前后基线对照 + 清理清单含保留原因）（验证：证据落 `dev-notes/test-reports/`，逐项区分已回收与因属基线而保留）

## 6. 集成

- [x] 6.1 在 andops 内 `and update` 自装并校验（验证：andops `.opencode/` 出现 `and-machine`；`.andops-manifest.json` 与声明面正确）
- [x] 6.2 红线回归：三件套（and-qualify / and-admit / and-tidy）行为不回归（验证：三件套既有测试全绿，且指向机器域的新红线表述一致）
