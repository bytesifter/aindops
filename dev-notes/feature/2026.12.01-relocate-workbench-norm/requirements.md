# 迭代需求：relocate-workbench-norm

- 分支：feature/relocate-workbench-norm
- 批次：2026.12.01

## 需求清单

- R-1 规范归位：`norms/flow/AGENTS-openspec.md` 改名 `AGENTS-workbench.md`，H1 改「变更工作台规范」，触发条件由「执行 openspec 操作」改为「变更工作台作业」，路由表与 norm-map 同步（change `relocate-workbench-norm`）。
- R-2 去工具复述与死机制：§四 34 行压到 8 行（删 YAML 模板 / `<project_context>` / `project.md` 迁移）；§二 删「三类任务自动归类」与指向不存在的钩子行；§三 删 `validate` 注；§一 去命令枚举（同上）。
- R-3 引用面一致：活跃面旧名 0 命中；`.dsh` 镜像 12 件、核心快照 2 件重生成；`norm_keywords.yaml`「钩子表」锚修正为 §三；文章内 `AndOps` 清零（两 change 合并口径）。
- R-4 程序面不回退：六检查器与 BOM 守卫全绿（同上）。
- R-5 文章重主题：标题改《openspec 指令的 token 账单：每轮重打如何堆出十九份副本》；结构 7 节改 6 节；首轮全价、86% 历史重读、用户输入占 0.13% 三项入文（change `rewrite-skill-invocation-article`）。
- R-6 文章口径可复算：数字冻结在样本 `b04e8bb3`（2026-12-01 复算）；正文只引不重算，复算代码入库；机械规则 0 错（同上）。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 名实错位：文件名叫 openspec，内容 2/3 是工作台治理；错名让收口链只能靠硬指针够规则 |
| R-2 | P1 | 双事实源：工具在运行时自注入 `instruction`，规范再抄一份会随版本漂移 |
| R-3 | P1 | 断链：旧名散在 40 文件 / 81 处，改名后漏一处即读到不存在的文件 |
| R-4 | P1 | 检查器绿是本轮可验收面；规范面回退等于把错误规则写进分发面 |
| R-5 | P2 | 宣导面，不改变运行行为；但标题与正文若只换题不换证，会触发布红线 |
| R-6 | P2 | 数字可复算是文章可信度前提；缺它则「账单」主线不可复核 |

## 判据摘要

- R-1：`ls norms/flow` 无旧名；`AGENTS.md` §二 路由行指向 `AGENTS-workbench.md` 且触发含「变更工作台作业」；`check_norm_map.py .` rc=0。
- R-2：`grep` `operations:` / `project_context` / `三类任务各至少一项` 全 0 命中；§四 行数 ≤ 8。
- R-3：活跃面 `grep AGENTS-openspec` = 0；`check_skill_copy_sync.py` 0 处不一致；`check_core_snapshot.py` rc=0；`norm_keywords.yaml` 中「钩子表」锚为 `§三`；文章内 `AndOps` 0 处。
- R-4：`check_norms.py .` errors=0；`check_skill_contracts.py` 0 处命中；`check_docs.py .` OK；`check_bom_free.py .` 0 处；静态检查 `shell-syntax` rc=0。
- R-5：文章 H1 与 proposal 一致；H2 一至六连续编号；第二节含 `121,593` 与 `2.4%`；第三节含 `14.0%` 与 `86.0%`。
- R-6：正文数字与迭代 `design.md` 口径表一致；复算代码含样本路径变量与时点说明；`aind-article-validate` 机械规则 0 错误。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 经 `aind update` 的下游项目 | 规范文本随分发刷新（含改名后的路径）；无契约 / 声明面变更；下游若自建指针指向旧路径，需在下次 `aind update` 后自查 | 否 | 无 |

**最后更新**：2026-12-01
**版本**：0.1
