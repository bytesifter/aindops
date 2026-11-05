# Tasks：align-skill-norm-pointer

## 1. 规范解析器（L3 基座）

- [x] 1.1 新建 `skills/_shared/norms_resolver.py`：实现解析顺序（本地 norms/ → 根 AGENTS.md 的 `andops:pointer` → 规范文件），支持 `AGENTS-x.md` 与 `AGENTS-x.md#§y` 两种参数，不可达抛 `NormUnreachableError`；验证：单测覆盖三步各一例 + fail-closed 一例（指针悬空、文件缺失）
- [x] 1.2 新建 `skills/_shared/tests/test_norms_resolver.py` 并接入现有测试入口；验证：测试运行通过，与 `_shared/tests/` 现有风格一致

## 2. 守卫扩展（L3 全 skill 纳管）

- [x] 2.1 新建 `skills/_shared/tests/norm_keywords.yaml`：从 norms 各文件窄口径抽取判据关键词清单（AGENTS-test §三、AGENTS-deploy 部署域、AGENTS-docs §1.8 等标志性判据词）；验证：清单每条注明来源文件与 §锚
- [x] 2.2 扩展 `skills/_shared/tests/check_norms.py`：①纪律头四件套完整性检查（①③档查四件套、②档查轻量头）；②复述回潮检查（关键词行必须同现指针句）；③指针链健康检查（`AGENTS-x.md §y` 的文件与锚可达，复用 norms_resolver）；验证：对存量全 skill 跑一次，产出复述点清单文件
- [x] 2.3 新建守卫自测（三检查各覆盖命中/豁免两例）；验证：自测通过，且守卫对「machine-standards.md（达标样本）」零误报

## 3. 纪律头补齐（L1 全 skill 轻量）

- [x] 3.1 ①档缺口补齐：`discard-standards.md` 补禁复述边界句；`intents.md` 定性（倾向并入 machine-standards.md）；验证：守卫四件套检查通过
- [x] 3.2 ②档轻量头补齐：article-validate `red-lines.md`、design-audit / implementation-audit / upstream-audit `audit-standards.md` 补引用基准 + 相关文件；验证：守卫轻量头检查通过
- [x] 3.3 `_shared/references/` 6 个契约文档按档位补头并纳入守卫清单；验证：守卫全清单零红项（复述点清单中属 L1 范围的条目清零）

## 4. 集中迁移与漂移修正（L2 实质改写）

- [x] 4.1 `verify-standards.md`：测试分层判据复述迁指针（AGENTS-test 对应 §），语义判定句改「依 AGENTS-x §y + 留痕」；验证：守卫复述检查清零 + 该文件守卫四件套通过
- [x] 4.2 `integration-standards.md`：收口契约判据复述迁指针（AGENTS-deploy 对应 §）；修 :154 口径混用；§九补 runs 回传义务 + 禁幻影目录名；验证：同上
- [x] 4.3 `and-feature-admit/SKILL.md` description 误述修正（测试计划产出者表述对齐 AGENTS-docs §1.8）；核对修正探索期实测 4 处漂移逐条销账；验证：守卫全量零红项 + 漂移清单逐条标注修正提交

## 5. 宪法触点（与 L2 同批）

- [x] 5.1 `norms/AGENTS-skill.md` §四 references 定位条款改写（操作面 + 私有标准随包 + 指针/活读引用）；验证：与根 AGENTS.md 注记措辞互恰，无强度不一的重复规则（宪法 §六.7）
- [x] 5.2 根 `AGENTS.md` 口子注记收敛（补「随包标准 [禁止] 复述 norms 规则正文」）；更新「最后更新」与版本号；验证：`check_norms.py` 对 norms 全量通过

## 6. 集成验证

- [x] 6.1 收口套件全量跑（含扩展后 check_norms + norms_resolver 测试 + 守卫自测）；验证：全绿，证据指纹入库
- [x] 6.2 在一个目标项目（如 myagent）实测指针链解析可达；验证：norms_resolver 对目标项目根返回正确规范文件路径

## Workflow follow-up

- 按 qualify 流程走本 change 准出（测试计划按新契约落 dev-notes/test-plans/）。
- 准出后执行 and-feature-admit 完成准入。
