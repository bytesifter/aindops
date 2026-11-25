# Design

## Context

现状约束（动机见 `proposal.md`，不在此复述）：

- 动词分发表已是八动词实况：`deploy/deploy.sh:1900` 识别 `wait`，`:1909-1918` 分发 build / up / check / smoke / test / wait / recycle / prune，未知动词走 `usage` + exit 2（`:1918`）。帮助面 `usage()`（`:24-35`）只列七动词且 `test` 行只写 `--layer`（`:30`）。
- ns 派生唯一实现在 `deploy/deploy.sh:254-263`（`ns_derive`）：`<namespace>[-<ns_prefix>]-<分支归一>`，归一 = 小写、非字母数字转 `-`、折叠连续 `-`、去首尾，全串超 63 时截 54 + 8 位哈希。本仓 `namespace: andops`、`ns_prefix` 为空（`deploy/project.yaml:14`、`:18`）。
- `--branch` 缺省在分发层一次性填充：`:1906` 取 `git branch --show-current`，为空时 `:1907` 取 `detached-<HEAD 短 SHA>`。因此 verb 级在正常分发路径下拿到非空 `BRANCH`；`verb_wait` 的 `:1522` 与 `verb_test` 的 `:1167` 的「缺 --branch」守卫在正常分发路径不可达。这是本条不得误导文档的关键事实。
- 报错现场：`wait` 在 `:1558`、`test --collect` 在 `:1209`，均在 ns 派生之后（`:1526`、`:1196`），文案为「不在预期 ns …（kubectl 查无此 Job——核对 --branch 与提交分支一致）」。
- 文档现状：`deploy/README.md:26-28` 已有 `test --async` / `test --collect` / `wait` 三行（提交 `ef9cb066`）；`:34-38` 只有「流水线顺序与 ns 自举」，无 `--branch` 缺省口径。
- 规范现状：`./norms/AGENTS-deploy.md` §三 `:88` 已含「`--branch` 缺省当前分支」，§四 `:184-192` 已含派生政策与存量迁移义务；本条不改规范。
- 测试现状：契约测试 (10) 组（`deploy/tests/entry-contract.test.sh:643-709`）每次调用都显式传 `--branch`（`:658`），**没有任何场景覆盖缺省派生**；`usage` 文本无断言。

## Goals / Non-Goals

**Goals：**

- 让「`wait` / `test --collect` 存在」与「detached 树须显式 `--branch`」在同一处可发现：入口帮助面 + 项目文档落点。
- 让 detached 树的失败现场自解释（已裁决采纳入口提示，见 D3 / D4），把处置写在报错里。
- 保持零行为变化：动词语义、ns 派生、退出码、`stdout` / `stderr` 纪律全不变。

**Non-Goals：**

- 不改 ns 派生规则，也不按树形态特判分支或 ns。
- 不改动词分发表、参数解析、退出码。
- 不改 deploy port 稳定契约表（`docs/architecture/system-model.md:131-133`，归 `sync-deploy-port-verbs`）。
- 不改规范与 skill 编排标准；README 只承载 T2 场景说明，不复述规范条文。
- 不给 `prune` 补 README 行：`deploy/README.md:22-30` 动词表新增 `prune` 行归 F-89 的 `sync-deploy-port-verbs`（与本条同批），边界见 `proposal.md` 的「不覆盖」。

## Decisions

### D1 派生口径写在项目文档，不写进规范

`deploy/README.md` 新增或扩展一节，写：派生公式与归一（指 `deploy/deploy.sh:254-263`）、缺省填充（指 `:1906-1907`）、detached 后果、可执行处置。

理由：通用规则已是 `./norms/AGENTS-deploy.md` §三 / §四 的正文；「T2 树恒 detached」是 skill 编排约定（`./skills/and-feature-admit/references/integration-standards.md` §8.1），其后果只在项目执行侧可观察。README 本身就是入口契约的项目落点（`deploy/README.md:5` 指入 `openspec/config.yaml` context）。

备选与否决：写进规范 §四 → 违反本条禁止区，且会把 skill 场景绑进跨项目通用规范；写进 `integration-standards.md` §8.1 → 跨域改 skill，另立。

[必须] 该节只写「后果 + 处置」，规则本体用指针 `./norms/AGENTS-deploy.md §四`，[禁止] 复述条文（同一主题单一权威，`./AGENTS.md` §六.7）。

### D2 帮助面只补 `usage()`，不从分发表生成

改 `deploy/deploy.sh:30` 的 `test` 行补异步与收证形态；在 `:31` 前新增 `wait --job <句柄> [--branch <分支>] [--max-wait N] [--timeout S] [--json]` 行。

理由：分发表只知动词名不知参数形态，机械生成会丢掉 `usage` 现有手写的参数形状；且 `usage` 是未知动词的唯一对外陈述（`:1918`）。

备选与否决：从 `:1909-1918` 生成 → 参数信息不在表内，收益为零、还引入顺序耦合。

[禁止] 在 `usage` 里写行为细节或规范正文；[禁止] 改 `--help` 退出码（`:1902` 现为 exit 0）。

### D3 提示触发用分支名形态判定，不依赖树的真实状态（已裁决采纳）

新增纯函数（建议名 `detached_branch_hint`，输入 `BRANCH` 与派生 `ns`，stdout 输出空串或提示文本），触发条件 = `BRANCH` 匹配 `^detached-[0-9a-f]{7,}$`。2026-11-24 人裁决：**采纳入口提示**（文档 + 帮助面 + 报错现场三者一起做）。

理由：`:1907` 的自动值恒为 `detached-<短 SHA>`，短 SHA 是 7 位以上 hex，形态可判；纯文本判定不需要额外 git 调用，且**可测**——契约测试在现有固定 `REPO_ROOT` 下无法制造真实 detached 状态（`:1906-1907` 只看入口所属仓库）。

备选与否决：`git symbolic-ref -q HEAD` 判真实 detached → 更精确，但测试必须真造 detached 检出或新增测试专用环境变量，前者在固定 `REPO_ROOT` 的测试模型里做不到，后者扩大入口契约面。误报面只剩「分支名恰为 `detached-<7 位以上 hex>`」，且提示纯建议性、不改行为（碰撞概率未验证，接受）。

### D4 提示就地改写 `die` 的括号处置，且只在 stderr

两处 `die` 文案（`:1209`、`:1558`）按 `detached_branch_hint` 的结果二选一措辞：

```sh
# detached 树命中：括号内改为「当前树为 detached：HEAD <短SHA>，ns 由缺省派生，与提交侧不同
#                       ——请显式传 --branch <提交分支>（T2 场景为 --branch master）」
# 未命中：保持原文案「核对 --branch 与提交分支一致」（[禁止] 在正常分支上多出一段无关噪声）
```

理由：原设计「追加第二行」会让文案自相矛盾（前面说「核对 --branch」，后面又说「你没传 --branch」）。就地改写让同一句只说一个真相；`die()` 只写 stderr（`:21`），[禁止] 触碰 `stdout`。

关键串保留：无论哪一支，`不在预期 ns` 必须仍在（既有契约断言 grep 它）；原文案的关键词只在未命中的正常路径上原样保留。

备选与否决：追加第二行 → 与原文案自相矛盾，弃；改成全新错误串 → 打断依赖原文案的断言与消费方，弃；把提示写进 `stdout` → 违反 `./norms/AGENTS-deploy.md` §3.1，弃。

### D5 文档须用「HEAD 短 SHA」而非台账的 `<fp8>`

README 与提示文案统一写「HEAD 短 SHA」（长度随 git `core.abbrev`，本仓实测 8 位），[禁止] 写 `fp8`。

理由：`:1907` 取 `git rev-parse --short HEAD`；`fp8` 是被测树指纹前 8 位（`:376-384` 经 `skills/_shared/worktree_merge_check.py` 的 `code_fingerprint`），两者语义不同。台账 F-99 行的 `<fp8>` 措辞会误导读者把 ns 尾段当成证据指纹。

### D6 文档必须写明「`--branch` 不是必填报错项」

README 该节 [必须] 说明：`--branch` 缺省由分发层填充（`:1906-1907`），所以「不传」不会报缺参，而是静默按当前树派生——detached 树下派生的 ns 与提交侧不同，才会在 `wait` / `test --collect` 报「不在预期 ns」。

理由：`verb_wait:1522` 与 `verb_test:1167` 的缺参守卫不可达；若文档写「不传 --branch 会报错」即为假陈述。这条是台账「`BRANCH` 空时给提示」设想的必要修正：触发条件不是「空」，而是「已被填充为 detached 自动值」。

## Risks / Trade-offs

- [风险] README 与规范 §四 双写后漂移 → 缓解：README 只写 T2 场景后果与处置，规则本体指 §四，改规范时无需双双改。
- [风险] `usage` 与分发表再次漂移（本条修完又落后）→ 缓解：契约测试加「`usage` 含 `wait` 与 `--collect`」的**关键词断言**，[禁止] 断言全文。
- [风险] 提示正则误报（真实分支名恰为 `detached-<hex>`）→ 缓解：提示为建议性、不改判定与退出码；碰撞概率低（未验证），记为已接受。
- [风险] 新文案打断既有断言 → 缓解：`不在预期 ns` 关键串在两支中均保留；既有 (10-a)~(10-d) 与 (11) 场景全部显式传 `--branch`，走未命中分支、文案原样不变；新增 (10-e) 只覆盖 detached 分支。
- [风险] 与同批 `sync-deploy-port-verbs` 撞文件 → 缓解：`proposal.md` 的「不覆盖」已划界；验收检查改动的文件集合不含 `docs/architecture/system-model.md`。

## Migration Plan

无迁移：不改派生规则、不产生新命名对象、不动存量 ns。合并即生效；回滚 = revert 本条提交（纯文案与帮助面，无数据态副作用）。与同批其它 change 无文件交集，合并顺序无依赖。

## Open Questions

1. **文档与入口提示是否一起做**（**已裁决 2026-11-24：一起做，采纳 C**）：文档解决「事先可知」，提示解决「现场可读」，二者不是替代关系；T2 的试错成本主要发生在失败现场，故本轮同时交付。原「仅文档」选项关闭。
2. **是否在 `./skills/and-feature-admit/references/integration-standards.md` §8.1 补「T2 detached 树须显式 `--branch master`」**（本条不做，属跨域）：若 skill 侧也要写，另立 change 或登记台账。
