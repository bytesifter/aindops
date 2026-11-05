# Design：align-skill-norm-pointer

## Context

现状三层：**全体系 14 个 standards/references 文件分三档**——①完整纪律头档 9 个（唯一权威声明 + 引用基准 + 禁复述边界 + 规范指针四件套齐全）；②活读机制档 4 个（red-lines / 三个 audit-standards，判据零落地、运行时从规范活读，语义等价于指针化但无字面纪律头）；③缺口 1 个（machine-manage `intents.md` 无引用基准无指针）。`_shared/references/` 6 个契约文档部分带纪律。

漂移证据（本轮探索实测）：4 处漂移全部在①档的 verify-standards / integration-standards；规范引用白名单（`openspec/config.yaml` context）早已声明「skills → norms：指针消费，[禁止] 复述规范正文」；`check_norms.py` 只查 norms 内部一致性，skill↔norms 边界无守卫。

远引链已可用：目标项目根 `AGENTS.md` 带 `<!-- andops:pointer -->` 指向 andops 根（`cli/src/agents.ts` 生成并记哈希），norms 按仓库根解析两跳可达——skill 在开发机运行（目标机仅被 ssh 直驱），语义判定读规范永远发生在 andops 在场之处。

## Goals / Non-Goals

**Goals:**

- 规则正文单一权威落在 norms，skill 侧全部指针/活读；规范改 → skill 行为即时跟随
- 复述回潮有机器守卫，指针链断链有 fail-closed，漂移在 CI 层被拦截
- 全 13 个 and-* skill + `_shared` 纳入同一纪律（用户拍板：不做双 skill 示范）

**Non-Goals:**

- 不动分发契约（norms 不随包——远引链实测可达，物理随包是已撤回的过度方案）
- 不改 9 个 openspec-* skill（规则源是 openspec schema，与 norms 体系无涉）
- 不动 `worktree_merge_check.py`（门禁引擎已闭环；Change B 另行扩展）
- 不强制活读档 4 个文件改造成纪律头结构（两种形态语义等价，只补轻量头）
- 不清理 standards 文件中的 skill 私有标准（作者集判定合法随包，宪法 §六.8 Q1）

## Decisions

### D1 规范解析器：解析顺序与 fail-closed

`skills/_shared/norms_resolver.py`（新模块，与现有引擎脚本同风格）：

```
resolve(norm_path)  # 参数形如 "AGENTS-test.md" 或 "AGENTS-test.md#§三"
  1. 项目本地 norms/<path>           → 命中即返回
  2. 根 AGENTS.md 找 <!-- andops:pointer --> → 解析目标根 → <root>/norms/<path>
  3. 均不可达 → NormUnreachableError（fail-closed）
```

- [禁止] 静默降级：解析失败必须报错并停，[禁止] 以「skill 自带旧文」兜底——fail-closed 比静默用旧规则更诚实，配健康检查守卫兜住。
- 备选「环境变量 ANDOPS_ROOT 直连」：不采纳为唯一路径，仅作解析顺序第 2 步失败后的可选捷径（留扩展点，不进首版）。
- skill 的 SKILL.md 标准驱动章写指针句（`判据见 AGENTS-test.md §三`），运行时 AI 经解析器取正文；解析器供守卫与未来机械检查复用。

### D2 复述回潮守卫的可判代理

完全语义判定不可机械化，取 grep 可判代理：**norms 判据关键词清单**（从各 norms 文件抽取每文件的标志性判据词，如 AGENTS-test §三 的「分层测试/测试计划」、AGENTS-deploy 的「就绪三态/分支派生/M 链」）在 skill 文件中出现时，同行必须同现规范指针句（`AGENTS-x.md §y` 或 `norms/` 路径）——关键词只允许出现在指针句里。

- 关键词清单落 `skills/_shared/tests/norm_keywords.yaml`，与 norms 文件一一对应；守卫报「关键词 X 出现在无指针的行」。
- 备选「skill 文件全禁模态句」：不采纳——skill 私有标准与操作编排合法使用模态句（宪法 Q1），一刀切会误杀。
- 已知误杀风险：standards 文件正文引用 skill 私有判据词与 norms 判据词重合（如「分层测试」既是 norms 判据也是操作步骤名）→ 关键词清单按「规范正文判据」窄口径收录，运营期按误报个案调整清单（守卫配置迭代，不改守卫逻辑）。

### D3 纪律头四件套标准形态与轻量头

以现有①档为标准形态（样本：`machine-standards.md`）：

1. 标题 + 「skill 内部唯一权威」声明
2. `> 引用基准：AndOps 仓库根（norms/... 按仓库根解析）`
3. 边界段含「[禁止] 在本文件复述规范规则正文（只可指针）」
4. 尾注「相关文件」列 norms 指针

活读档只补 2 + 4（轻量头），[禁止] 改其正文结构；`intents.md` 定性后并入 `machine-standards.md` 或补全四件套（实施时按内容定性，倾向并入——intents 是意图清单，非独立标准域）。守卫按档位分别校验（①③档查四件套，②档查轻量头）。

### D4 L2 迁移映射（实质改写仅 2 文件）

- `verify-standards.md`：测试分层判据（对象/范围/分层定义）→ 指针 `AGENTS-test.md` 对应 §；机械面（证据指纹、义务对账）已在引擎，确认无迁移；语义判定句改「依 AGENTS-x §y + 留痕」。
- `integration-standards.md`：收口契约判据（分支派生 / M 链 / 回收三对象）→ 指针 `AGENTS-deploy.md` 对应 §；顺修 :154 口径混用；§九 补 runs 回传义务与禁幻影目录名。
- `and-feature-admit/SKILL.md`：description 误述修正（测试计划产出者表述对齐 AGENTS-docs §1.8）。
- 4 处已测漂移逐条核对修正，修正原则：以 norms 为准绳，skill 复述句删除或改指针，[禁止] 反向改 norms 迁就 skill 现状。

### D5 宪法触点措辞

- `norms/AGENTS-skill.md` §四：references 定位从「承载本 skill 的规则正文」改为「承载操作面与 skill 私有标准（作者集判定随包）+ 规范指针；规范规则正文一律指针/活读引用」。
- 根 `AGENTS.md` 口子注记：保留四 skill 私有标准的随包事实（宪法 Q1 判定不变），但注记补「随包标准 [禁止] 复述 norms 规则正文，判据一律指针/活读」——收敛的是引用纪律，不推翻归属判定。

### D6 守卫落点与运行时机

三检查全部进 `skills/_shared/tests/check_norms.py`（扩展现有脚本，不另起炉灶），供 `and-norm-audit` Step1 与收口套件按绝对路径调用（根 AGENTS.md 已声明该位置为唯一声明处）；新增解析器自测与守卫自测落 `_shared/tests/`，与现有测试同风格。

## Risks / Trade-offs

- [守卫上线暴露存量复述点（比已知 4 处多）] → 实施期一次性清理，清单由守卫首次运行产出；清理原则同 D4（以 norms 为准绳）
- [判据关键词代理有误杀/漏杀] → 关键词清单窄口径收录 + 个案调整配置；漏杀由指针链健康检查与 and-norm-audit 语义审计兜底
- [活读使 andops master 实验中的规范即时影响下游 skill 行为] → 规范本身过 qualify/admit 双门才进 master，风险有背书；窗口期「语义按新规范、机械按旧引擎」接受并在收口报告中留痕
- [仓库挪位/换机器时指针悬空，skill 从自带规则变 fail-closed 停] → 属更诚实的行为；解析器错误信息直接给出「指针不可达」定位；守卫含指针链健康检查提前暴露
- [全 skill 一次改完爆炸半径大] → 实质改写仅 2 文件（D4），其余为 ~10 行级补头；守卫参数化后检查清单扩大不增逻辑复杂度；分两个提交批次（L1+L3 先行，L2 随后）控制回退粒度

## Migration Plan

1. 先落解析器 + 守卫（L3）与轻量补头（L1）——守卫就位后立即对存量跑一次，产出复述点清单
2. 再做 L2 两个文件的迁移与漂移修正——按守卫清单逐条清零
3. 宪法触点两处随 L2 同批提交（措辞与终态一致）
4. 回退：任一批次出问题按提交批次回退；skill 副本经 `and update` 重新分发即恢复
5. 准出时全量跑收口套件（含扩展后的 check_norms）作证据

## Open Questions

（无——范围、判据代理、宪法措辞均已在探索轮与用户对齐。）
