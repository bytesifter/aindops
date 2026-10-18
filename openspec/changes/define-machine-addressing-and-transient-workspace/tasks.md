# Tasks

> **上游引用**：`docs/roadmap.md`（部署环节：开发/测试机部署、环境生命周期）+ `docs/architecture/README.md`（规范层 / skill 层）。本 change 细化其「部署规范」条目（落点 / 寻址）；更细的技术方案层缺位，显式标注「不适用」（本 change 属机制对齐，不新增技术方案）。
> **文档影响**：产出 `norms/AGENTS-deploy.md`（规则正文）与 `dev-notes/requirements/define-machine-addressing-and-transient-workspace/README.md`（需求总览 + 下游承接项）；`docs/roadmap.md` 部署条目同步三词。行为正文落各 skill `references/`（见 §3）。

## 1. 机器面：基域名键与泛解析供给

- [x] 1.1 **编写测试**：机器面缺「基域名」时，供给与就绪判定非零退出并报告缺失，且**不回落**项目声明值或内置默认；验证：`skills/and-machine-manage/tests/` 新增用例断言退出码与原因文本含键名
- [x] 1.2 **编写测试**：泛解析供给幂等——重复执行不重复写解析配置、不覆盖既有无关记录，就绪判定仍通过；验证：`skills/and-machine-manage/tests/` 新增用例，断言两次供给后的解析配置与一次一致
- [x] 1.3 **实现代码**：机器面新增「基域名」键并纳入 `norms/agents-defaults.yaml` 的 `machine:` 段，且**补全两个转发点**（`am_pipe_payload` 与 `provision/provision.sh` 的 `AM_EXPORT`）；验证：1.1 通过；`grep` 确认两处均含该键
- [x] 1.4 **实现代码**：供给侧实现 `*.<基域名>` → 本机地址的泛解析与就绪校验（结果型判据，机制自定）；验证：1.2 通过；就绪读面可判「泛解析可用 / 基域名缺失」
- [x] 1.5 **实现代码（文档）**：`skills/and-machine-manage/references/machine-standards.md` 补「基域名」键与泛解析供给表述，并把**一次性域 `~/.andops/tmp/<项目>/`** 写入域编码（明确为一次性域、看管可整体清）；验证：文件含键 + 两处路径编码，且与 `AGENTS-deploy.md` 的落点条款不重复表述
- [x] 1.6 **同步与自检**：同步 `.opencode/skills/**` 副本；验证：`python3 skills/_shared/tests/check_skill_copy_sync.py` exit 0

## 2. 规范：工作面 / `ns` 归一 / host 派生 / 读面

- [x] 2.1 **编写测试**：`ns` 归一规则的**可执行校验**——对仓库内全部分支名套用规则，断言产出均为合法 DNS-1123 名（`[a-z0-9-]`、不以 `-` 起止、≤63）且互不相同；同时断言超长输入（归一后 > 63）走「前 54 + `-` + 8 位哈希」且不同输入不撞；验证：`skills/_shared/tests/` 新增脚本，对本仓 55 个分支名运行 exit 0
- [x] 2.2 **实现代码（规范）**：`norms/AGENTS-deploy.md` §四 补 `ns` 归一规则（`feature/align-x` → `feature-align-x`，保留 `feature-` 段；超长补哈希），并新增「目标机工作面」小节（一次性域落点 + 用后即清 + [禁止] home 根）与「外部入口 address」小节（`host = <ns>.<基域名>` 单层、基域名归机器面、[禁止] 写项目 `deploy/envs/`，缺值即不就绪）；验证：2.1 通过；`python3 skills/_shared/tests/check_norms.py .` exit 0
- [x] 2.3 **实现代码（规范）**：`norms/AGENTS-deploy.md` 就绪读面（§三 `check --json`）补 host 暴露要求；验证：条款存在且与设备 / 镜像判据并列，不与 §九 归属判据重复
- [x] 2.4 **实现代码（规范）**：`norms/agents-defaults.yaml` 的 `machine:` 段补基域名字面默认位（与 1.3 的键同名）；验证：`python3 skills/_shared/tests/check_declaration_keys.py` exit 0
- [x] 2.5 **实现代码（文档）**：`docs/roadmap.md` 部署条目补「工作面落点 · `ns` 归一 · 外部入口 host」表述；验证：表述为指针式（不复制 `AGENTS-deploy.md` 规则正文）

## 3. 消费侧行为正文（收口 / 看管）

- [x] 3.1 **实现代码（行为正文）**：`skills/and-feature-qualify/references/verify-standards.md` 补——验证用工作副本 = **既有分支工作树**（不新造对象类型、用完由 skill 移除）；一次性产物落 `~/.andops/tmp/<项目>/`；**先归档进测试报告、再清理**；验证：文件含三条，且与 `AGENTS-deploy.md` 落点条款为指针关系而非复述
- [x] 3.2 **实现代码（行为正文）**：`skills/and-env-tidy/references/governance-standards.md` 补——**声明落点之外**的项目副本 / 运行产物入只读清单，按 owner（入口 / 人 / 未归类）报告；验证：文件含该条，且报告字段与既有盘点模板一致
- [x] 3.3 **同步与自检**：同步 `.opencode/skills/**` 副本；验证：`python3 skills/_shared/tests/check_skill_copy_sync.py` exit 0

## 4. 外仓承接项（文档）

- [x] 4.1 **实现代码（文档）**：新建 `dev-notes/requirements/define-machine-addressing-and-transient-workspace/README.md`——需求总览（落点 / 归一 / 寻址 / 清理）+ 下游承接项（`myagent`：host 后缀改为机器面基域名；`mynewapi`：`ns` 补归一、`INGRESS_DOMAIN` 由项目 env 迁至机器面并支持运行时覆盖、`check --json` 补 host）+ 判据摘要；验证：逐项含目标项目、改动点与验收判据，且为指针式（不复述规范正文）
- [x] 4.2 **验证**：承接项与 `AGENTS-deploy.md` 条款逐条对齐（每条承接对应至少一条条款）；验证：核对表无空项，或逐条记明保留原因

## 5. 集成验收

- [x] 5.1 运行规范与声明一致性套件——`check_norms.py`、`check_declaration_keys.py`、`check_skill_copy_sync.py`、2.1 的归一校验脚本；验证：全部 exit 0
- [x] 5.2 运行 `openspec validate define-machine-addressing-and-transient-workspace`；验证：无错误
- [x] 5.3 与同域 in-progress change 核对：`align-machine-domain-value-flow`（机器面键集 + 两个转发点：以**键集并集**核对新键已入两处）、`align-machine-image-reclaim-guard`（floor 路径归属：确认 `tmp/<项目>/` 编码与其用例**不重叠**）、`align-deploy-config-attribution`（部署声明面归属：确认无同键两处定义）；验证：产出核对记录（逐项：文件交集 / 处置）
- [x] 5.4 环境层测试归因：本仓声明 `env: skip`、无 `deploy/deploy.sh`，环境层测试不适用；验证：在本 change 内显式记「不适用 + 依据」，[禁止] 静默略过
