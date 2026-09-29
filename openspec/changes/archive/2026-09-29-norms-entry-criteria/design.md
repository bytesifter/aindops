# Design

## Context

现状与约束见 proposal.md「Why」。补充设计所需的事实基线：

- 规范体系当前只有「层归属表」（`AGENTS.md` §二，何时加载），无「准入判据」（一条规则该不该进规范、放哪、怎么写）
- `AGENTS.md` §六 有 10 条元规则归 4 族；其中 §六.8 规范准入是原则声明，无操作性判据
- `AGENTS-language.md` §7 存在「项目可在其 spec 中扩展项目特有的对照表」——把项目特有内容推回规范的边界模糊
- `AGENTS-project.md` §5.3 分支管理完整复述 GitHub Flow / semver 正文（违反 §六.10 引用化原则），团队增量混在其中
- AndOps 自身 `openspec/config.yaml` context 为空（全注释模板）
- 约束：改动仅限规范文本 + 本项目 context，不改 skill 逻辑（skill 运行时经根 AGENTS.md 定位，天然兼容）

## Goals / Non-Goals

**Goals:**
- 把「规范准入三问」（归属 / 注入 / 引用）写成 `AGENTS.md` §六 的可执行判据
- 修正语言规范 §7 边界模糊（项目特有 → context）
- §5.3 分支管理引用化（官方正文一行引用 + 团队增量写全）
- AndOps 自身 context 补填，示范 Q1 落地

**Non-Goals:**
- 不引入新的「分类维度声明」（层之外的产物/过程轴）——那是独立方向，本次只补准入判据
- 不改 skill 逻辑、cli 模板、`agents-defaults.yaml`、其他规范文件
- 不建立行为 spec（skip_specs，符合 §六.9）

## Decisions

### D1 三问落点：扩写 §六.8，不新增孤立条目

三问是「规范准入」主题的可执行化，主题单一权威已属 §六.8（内容纪律族）。选择扩写 §六.8 而非新增 §六.11，理由：

- 符合 §六「新增元规则必须先归族，不新增孤立条目」——三问归内容纪律族（规范收什么、放哪）
- 不破坏 §六 编号结构（10 条元规则不变，§六.8 内部展开为判据）
- 避免「准入原则」（§六.8）与「准入判据」（新条目）两个权威源表述同一主题

**备选**：新增独立条目 §六.11 或独立章节「规范准入三问」——否决（主题重复、编号膨胀、违反归族）。

### D2 三问表述：三问三判据，Q1 归属 + Q2 注入 + Q3 引用

每条规则准入时依次过三问：

| 问 | 判据 | 落点 |
|----|------|------|
| Q1 归属 | 跨项目通用 → 规范；项目特有（目录/技术栈/放置规则/禁止区）→ context | 决定「进不进规范」 |
| Q2 注入 | 违反代价高需硬保证 → 根 AGENTS.md 摘要；代价中 → openspec 钩子表 / skill 运行时；代价低 → 路由表指向 | 决定「放哪层保证」 |
| Q3 引用 | 官方/开源标准正文 → 一行引用 + 链接；团队增量 → 写全 | 决定「怎么写」 |

**为什么按「代价」而非「频率」定注入**：频率高的规则（如语言）也可能代价低；注入强度应匹配「违反的破坏性」，否则软注入高代价规则会在事后审计才发现。

### D3 语言 §7 边界修正：spec → context

原句「项目可在其 spec 中扩展项目特有的对照表」中「spec」语义含混（易读作 openspec spec 或语言规范），且把项目特有内容留在规范层。改为：

- 通用翻译对照仍归 `AGENTS-language.md` §7（跨项目）
- 项目特有对照表由项目在 `openspec/config.yaml` context 中定义（本项目特有 → Q1 归属判据）

### D4 §5.3 分支管理引用化：官方正文一行引用 + 团队增量写全

按 Q3 拆分原 §5.3 的 5 条内容：

| 原内容 | 归类 | 处置 |
|--------|------|------|
| GitHub Flow：单一 master + feature/* 短分支 | 官方正文 | 一行引用 + GitHub Guide 链接 |
| `--no-ff` 合并保留合并提交 | 官方/通用实践 | 一行引用（GitHub Flow 语境） |
| semver tag `v<主>.<次>.<补>` | 官方标准 | 一行引用 + 链接 |
| `feature/<kebab-case 动词短语>`、worktree 承载、合并即回收 | 团队增量 | 写全 |
| [禁止] 直接向 master 提交、[禁止] 维护旧版本线 | 团队增量 | 写全 |
| 一 feature 一 merge 节点、master 失败快速恢复 | 团队增量 | 写全 |

改写后结构：

```markdown
### 5.3 分支管理

- 分支策略遵循 GitHub Flow（参考 https://docs.github.com/en/get-started/using-github/github-flow）：单一长期 `master` 集成分支 + `feature/*` 短分支
- 团队约定：
  - 开发分支 `feature/<kebab-case 动词短语>`：唯一开发分支，经 worktree 承载，合并 master 后即回收
  - [禁止] 直接向 master 提交开发工作；[禁止] 维护旧版本线（只向前修复，修复同样走 `feature/*` → master → 新 tag）
  - 合并 master 保留合并提交（--no-ff），一 feature 一 merge 节点；master 测试失败快速恢复（就地修或 revert）
- 发布：遵循 semver（参考 https://semver.org/），master 测试通过后打 tag `v<主>.<次>.<补>`，事件驱动，由人工/CI 执行
```

### D5 AndOps 自身 context 补填（示范 Q1）

`openspec/config.yaml` context 填入本仓库目录结构描述（顶层目录职责 / 放置规则 / 禁止区），按 openspec §3.1 要求。内容基于当前实际结构：

```yaml
context: |
  # 目录结构
  norms/    团队规范体系（AGENTS-*.md + agents-defaults.yaml）
  skills/   技能定义（and-* 审计与运维 skill）
  cli/      AndOps CLI 工具（TypeScript）
  docs/     团队级文档（process-vision.md 等）
  articles/ 技术文章产物
  openspec/ 变更与 skill 行为契约
  # 放置规则
  规范正文放 norms/，根目录只留 AGENTS.md 路由表
  新增 skill 放 skills/<name>/（含 SKILL.md + references/）
  # 禁止区
  根目录不散落规范文件（AGENTS-*.md 一律在 norms/ 下）
```

## Risks / Trade-offs

- **[风险] §5.3 引用化后 AI 执行分支操作漂移** → 缓解：团队增量完整保留写全；官方部分一行引用 + 链接兜底；worktree 相关操作由 skill 承载（强机制）
- **[风险] 根 AGENTS.md 摘要过度膨胀** → 缓解：Q2 只对高代价规则摘要；其余规则仍走路由表指向，不迁移正文
- **[风险] 审计 skill 对规范文本结构变化敏感**（and-norm-audit / and-design-system-audit 运行时抽取） → 缓解：skill 均为运行时经根 AGENTS.md 定位抽取、不写死文件名/章节；§六.8 扩写与 §5.3 引用化不改文件归属，抽取逻辑天然兼容
- **[风险] 三问判据过主观**（「高代价」「项目特有」无硬标准） → 缓解：判据给方向 + 示例，具体裁决由人定（与 §六「家族归属存疑时按二分判定，由人定」一致）

## Migration Plan

纯文档变更：扩写 `AGENTS.md` §六.8、修正 `AGENTS-language.md` §7、引用化 `AGENTS-project.md` §5.3、补填 `openspec/config.yaml` context。落地验证：

1. `openspec validate --all` 全绿
2. 全量 grep 确认无指向被改内容的失效引用
3. `and-norm-audit` 对改动后规范体系抽查通过（八维度）
4. 版本号更新：`AGENTS.md`（4.1 → 4.2）、`AGENTS-language.md`（1.2 → 1.3）、`AGENTS-project.md`（4.2 → 4.3）

无部署、无回滚（git 可追溯）。

## Open Questions

无。
