<!-- andops:snapshot from norms/core/norm-ownership-contract.md @ 6bcc2574edab -->
# 规范归属契约（Norm Ownership Contract）

本文件是 AndOps 2.x **规范所有权 / 分发 / 优先级**的跨体系契约。规范体系元规则归 `../../AGENTS.md` §二 / §六.8；分发动作归 `../../cli/README.md`；本文件只定义 core / business / 声明值三类归属与分发语义，不复述规范正文。

> 引用基准：AndOps 仓库根（`norms/...` 按仓库根解析）。

## 一、三类归属

| 类 | 定义 | 谁拥有 | 分发 | 典型 |
|---|---|---|---|---|
| **core 契约** | skill 消费、门禁依赖、违反即阻断 | AndOps | 单源指针 | `AGENTS.md` / `AGENTS-skill` / `AGENTS-deploy` / `AGENTS-openspec` / `AGENTS-priority` / test 契约 / docs 结构 / project 路由 |
| **business 约定** | 团队风格、技术栈偏好、可被人调整 | 业务项目 | 副本（可改） | `AGENTS-code` / `AGENTS-writing` 文风 / `AGENTS-article` / `AGENTS-feishu` / `AGENTS-notebook` / test 栈约定 / docs 文风 |
| **声明值** | 不是规则正文，是取值 | 业务项目 | data | `andops.yaml` / `openspec/config.yaml` context / `deploy/project.yaml` / `machines/` / `agents-defaults.yaml` |

- 混合文件 [必须] 物理拆：`AGENTS-test` → core 契约 + `AGENTS-test-conventions`；`AGENTS-docs` → core 结构 + `AGENTS-docs-style`。
- `AGENTS-writing`：语言政策（简体中文）归 core；文风归 business。
- 每个主题只有一个 owner；[禁止] core 与 business 各写一份。

## 二、分发

```text
core：目标项目根 AGENTS.md 持指针，指向 AndOps 源仓；and update 刷新指针
business：and init 从 cli/templates/norms/business/ 复制到 <项目>/norms/；manifest 存哈希
          未改 -> refresh；已改 -> blocked；--force-norms 显式覆盖
声明值：and init 生成模板；and update 缺补，不覆盖
```

- business 文件头 [必须] 带 `<!-- andops:business-norm -->` + 归属 + 可编辑 + 默认版本。
- [禁止] 用 `and update` 无差别覆盖业务已改文件；[禁止] 把 core 复制到项目（会漂移）。

## 三、优先级

```text
core 契约 > business 约定 > default / 声明值
```

- 业务约定 [禁止] 重定义 core 主题；core 未覆盖处，业务约定生效；都未覆盖，用默认值。
- 冲突时 core 胜；业务可选择实现手段，但 [必须] 满足 core 契约。
- 两套基址：core = AndOps 源仓；business = 目标项目根；skill 指针 [必须] 标 `[core]` / `[business]`。

## 四、项目根 AGENTS.md = 规范组合根

```text
<项目>/AGENTS.md
  +-- core: {{ANDOPS_REPO}}/AGENTS.md
  +-- business: ./norms/AGENTS-*.md
  +-- declarations: openspec/config.yaml context / <宿主>/andops.yaml / machines / deploy/project.yaml
```

- [禁止] 只写 core 指针而漏 business；[禁止] 把 business 内容并进 core 指针文件。
- 旧版「纯指针」根 AGENTS.md 被视为 2.x BREAKING，需 `and update` 迁移。

## 五、校验

| 检查 | 范围 | 权威 |
|---|---|---|
| `check_norms.py` | core 规范一致性 | `../../AGENTS.md` §六 |
| `check_business_norms.py`（新） | business 规范头 / 链接 / 不重定义 core | 本契约 |
| manifest 哈希 | business 副本漂移 | `../../cli/src/agents.ts` 同构语义 |

## 六、边界

- 本契约不定义规范正文；正文归各 `AGENTS-*.md`。
- 本契约不定义项目目录结构；项目事实归 `openspec/config.yaml` context。
- 本契约不定义 skill 行为；行为归 `skills/`。

**最后更新**：2026-11-13
**版本**：2.0
**相关文件**：`../../AGENTS.md` §二 / §六.8、`../../cli/README.md`、`../../cli/templates/AGENTS.md.template`、`../tests/check_norms.py`
