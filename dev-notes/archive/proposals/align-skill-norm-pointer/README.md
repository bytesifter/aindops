# 迭代技术方案:align-skill-norm-pointer

> 本文件是本仓迭代技术方案(迭代层权威,`norms/AGENTS-docs.md` §1.8);openspec change `align-skill-norm-pointer` 的 design.md 是其落地层加工件,本文件与之一致(D1-D6 对应沉淀)。
> 需求文档:`../requirements/align-skill-norm-pointer/README.md`(R-1-R-7)。
> 最后更新:2026-11-05

## 一、决策摘要

| 决策 | 内容 | 对应需求 |
|------|------|---------|
| D1 规范解析器 | `skills/_shared/norms_resolver.py`:三步解析(本地 norms/ → 根 `AGENTS.md` `andops:pointer` → 规范文件),支持 `AGENTS-x.md` 与 `AGENTS-x.md#§y`;不可达抛 `NormUnreachableError` fail-closed,[禁止] 静默降级 | R-4 / R-5 |
| D2 复述守卫可判代理 | grep 代理:norms 判据关键词清单(窄口径,`norm_keywords.yaml` 按文件对应)在 skill 文件出现时同行 [必须] 同现指针句;误杀按个案调整清单(配置迭代,不改守卫逻辑) | R-3 |
| D3 纪律头四件套标准形态 | 以 `machine-standards.md` 为样本(唯一权威声明 + 引用基准 + 禁复述边界 + 尾注相关文件);活读档只补轻量头(2 + 4),[禁止] 改其结构;`intents.md` 倾向并入 machine-standards | R-1 |
| D4 L2 迁移映射 | 实质改写仅 2 文件(verify-standards / integration-standards)+ admit `SKILL.md` description 修正;修正原则以 norms 为准绳 | R-2 |
| D5 宪法触点措辞 | `AGENTS-skill.md` §四:references = 操作面 + skill 私有标准(作者集随包)+ 规范指针;根 `AGENTS.md` 注记补「随包标准 [禁止] 复述 norms 规则正文」——收敛引用纪律,不推翻归属判定 | R-6 |
| D6 守卫落点 | 三检查全进 `skills/_shared/tests/check_norms.py`(不另起炉灶,根 `AGENTS.md` 已声明该位置唯一);解析器自测与守卫自测落 `_shared/tests/` | R-3 / R-4 |

## 二、实现顺序

1. 先落解析器 + 守卫(L3)与轻量补头(L1)——守卫就位立即对存量跑一次,产出复述点清单。
2. 再做 L2 两个文件迁移与漂移修正——按清单逐条清零;宪法触点随 L2 同批(措辞与终态一致)。
3. 分两个提交批次(L1+L3 先行、L2 随后)控制回退粒度;skill 副本经 `local_copy_sync.py` 同步后运行期生效。

## 三、风险与兜底

- 守卫上线暴露存量复述点(比已知 4 处多)→ 实施期一次性清理,清单由守卫首次运行产出。
- 关键词代理误杀/漏杀 → 窄口径收录 + 个案调整;漏杀由指针链健康检查与 `and-norm-audit` 语义审计兜底。
- 仓库挪位指针悬空 → fail-closed 更诚实,错误信息直接定位;守卫健康检查提前暴露。
