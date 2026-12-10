# Proposal

## Why

`articles/skill-invocation-discipline.md` 的数据与结论没有问题，但表达像实验室报告直接投给读者：`A 臂/B 臂`、`副本`、`注入`、`全价`、`miss`、`断裂` 等术语首次出现时没有解释；开篇是实验设置而非“为什么读”；数字密度高、结论重复、缺少机制图；§七 整章代码像附录。对照 `norms/team/AGENTS-article.md` §3.1（开篇与标题内容化）、§3.3（自造隐喻须解释）、§3.5（反写作过程叙述与人读面）、§3.6（可读性），属于表达层不合规。

## What Changes

- 保留：实验前置的章节顺序、全部 v1 数字与判决、7 章结构；v2-min 方向抽查与 v1 一致，不引入新数据。
- 术语与命名：`A 臂/B 臂` → 甲组（每轮重打）/ 乙组（只打一次）；`注入`、`副本`、`全价`、`断裂`、`miss`、`探针`、`诱饵`、`入口检查` 在首次出现处一句话解释。
- §一 重写：题眼 + 动机 + 机制速写进入开篇；表格压到 3 行；“三个读法”列表改为叙述；行为结果保留。
- 七章标题改为读者语；删写作过程叙述与重复结论；§二 增加“成本发生链”图；§七 收束，末章保留可执行判断。
- 事实语气修正：推测改为“由此推断/我们的观测”；内部规范引用改成读者可理解的表述。

## Capabilities

### New Capabilities

- 无。纯文章表达改写，`.openspec.yaml` 声明 `skip_specs: true`。

### Modified Capabilities

- 无。

## Impact

- 只改 `articles/skill-invocation-discipline.md`；不动 `dev-notes/analysis/20261201-skill-injection-benchmark/report.md`、`data/`、结论与数字。
- 不影响产品代码、`norms/`、`skills/`。
