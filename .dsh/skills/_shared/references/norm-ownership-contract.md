<!-- andops:snapshot from norms/core/norm-ownership-contract.md @ 02335f693f47 -->
# 规范归属契约（Norm Ownership Contract）
> 类型：**契约**

本文件是 AINDops 2.x **规范归属 / 分发 / 基址**的跨体系契约。**层归属与成员只在根 `./AGENTS.md` §二 维护**（§六.1）；分发动作归 `./cli/README.md`（§六.9 工具契约）；本文件只定义基址、送达与校验语义，不复述层清单与规范正文。

> 引用基准：AINDops 仓库根（`norms/...` 按仓库根解析）。

## 一、归属（指针）

四层 `core` / `flow` / `team` / `project` 的定义、成员与偏离权见根 `./AGENTS.md` §2.1 / §2.2 / §2.3；本契约 [禁止] 维护第二份清单。

- 归属回答「主体是谁、项目能偏离到什么程度」；内容域（原则 / 流程 / 团队约定）不参与分层。
- 同一份文件只属一层；混合内容 [必须] 物理拆（先例：`AGENTS-test` = 核心层对象与分层 + 流程层计划与报告 + 团队层栈约定；`AGENTS-docs` = 核心层类型与落点 + 流程层三件套 + 团队层文风）。
- 已退役的层名：`business`（旧团队层）、`默认值层`（现为团队层的送达机制与取值面）。[禁止] 在新正文中继续使用。

## 二、基址与送达

```text
core / flow / team：住 AINDops 仓，项目根 AGENTS.md 单源指针送达
                     （{{AINDOPS_REPO}}/AGENTS.md → norms/{core,flow,team}/）
                     aind init 脚手架指针；aind update 刷新指针；[禁止] 复制规范正文进项目
project：随项目走，住 <项目>/norms/project/；aind init 建目录，aind update 不写其中内容
取值：norms/agents-defaults.yaml 在 AINDops 仓；项目以声明面覆盖（aindops.yaml / config context / machines）
快照：core 契约在 skills/_shared/references/ 为生成物（[禁止] 手改），供跨机 / 源仓不可达时读
```

- 两基址：**AINDops 仓**（core / flow / team）与**项目目录**（project）；skill 指针 [必须] 标 `[core]` / `[team]` / `[project]`。
- [禁止] 用 `aind update` 覆盖项目层内容；[禁止] 把 core / flow / team 复制进项目（会漂移）。

## 三、偏离与冲突

- 偏离权：core 无；flow 可调整与扩充（机制另立）；team 由团队整份改、项目可声明特例；project 即特例。
- 层是四个**域**，互不重叠，因此 [禁止] 按层排序做冲突裁决：
  - 同层同主题出现两份正文 → 配置错误（`check_norms` 报红），[禁止] 静默降级；
  - 项目特例与团队约定冲突 → 以项目特例为准，但 [必须] 显式声明（写入 `norms/project/`，[禁止] 改写团队正文）；
  - 用户明确指令最高（根 `./AGENTS.md` §五）。
- 项目未建 `norms/project/` 时，新增项目级约定的暂落点 = 项目根 `AGENTS.md` 的「项目约定」标注段或项目规划文档，[必须] 带「待迁入 `norms/project/`」标注；已建目录后 [必须] 迁入 `norms/project/`，暂落态不长期化。
- 团队约定 [禁止] 重定义 core 主题；core 未覆盖处团队约定生效。

## 四、项目根 AGENTS.md = 规范组合根

```text
<项目>/AGENTS.md
  +-- core: {{AINDOPS_REPO}}/AGENTS.md       （core / flow / team 路由）
  +-- project: ./norms/project/AGENTS-*.md  （项目特例；缺目录按「未声明」；有标注暂落点时按「待迁入（暂落 <位置>）」记账，不再静默未声明）
  +-- declarations: openspec/config.yaml context / <宿主>/aindops.yaml / machines / deploy/project.yaml
```

- [禁止] 只写 core 指针而漏 project 指针；[禁止] 把团队层或项目层内容并进指针文件。
- 暂落点张力消解：暂落内容以根 `AGENTS.md` 内显式「项目约定」标注段承载，属根 `./AGENTS.md` §2.2 项目根 `AGENTS.md` 行已有的「项目自己的约定与声明」席位，不构成把项目层正文并进指针文件的第二份清单；路由表位格不扩（标注段不进根 `./AGENTS.md` §二 成员表），暂落项目规划文档时根 `AGENTS.md` 保持指针式不动；建目录后迁 `norms/project/`，标注段撤除。
- 旧版「纯指针」根 AGENTS.md 与旧 `norms/business/` + `norms/defaults/` 副本视为 3.x BREAKING，由 `aind update` 一次性迁移（已改副本转入 `norms/project/`，未改删除）。

## 五、校验

| 检查 | 范围 | 权威 |
|---|---|---|
| `check_norms.py` | 规范一致性（层成员、引用、元数据、类型面） | 根 `./AGENTS.md` §二 / §六 |
| `check_norm_map.py` | 规范地图 ↔ §二 ↔ 目录 三方对拍 | 本契约 §一 + `./docs/reference/norm-map.md` |
| `check_core_snapshot.py` | 核心层契约与 skill 侧快照一致 | 本契约 §二 |

## 六、边界

- 本契约不定义规范正文；正文归各 `norms/` 文件。
- 本契约不定义层成员；成员归根 `AGENTS.md` §二。
- 本契约不定义项目目录结构；项目事实归 `openspec/config.yaml` context。
- 本契约不定义 skill 行为；行为归 `skills/`。

**最后更新**：2026-12-13
**版本**：3.2
**相关文件**：`./AGENTS.md` §二 / §六.8、`./cli/README.md`、`./cli/templates/AGENTS.md.template`、`./skills/_shared/tests/check_norms.py`、`./docs/reference/norm-map.md`
