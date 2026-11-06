# 改绑 115 硬编码假设静态检索留痕（rebind-andops-machine-115 任务 4.1）

- 时间：2026-11-06
- 检索范围：本分支全仓（`git grep`，排除 `.git`；历史面单独分类）
- 检索词：`192.168.56.101`（IP 硬编码）、`machines/active` / `101.env` / `active=101`（指针与机器名假设）
- 结论先行：**实现面零需改**——生产代码（`deploy/` `norms/` `docs/` `cli/`）零命中；技能脚本全部动态读指针（`am_machine_name`）；命中仅四类：101 本体声明、自足单测 fixture、历史证据、归档工作台，均按意图保留。

## 一、IP 硬编码命中分类与裁决

| 类 | 落点 | 命中数 | 裁决 | 依据 |
|----|------|--------|------|------|
| A1 本体声明 | `.opencode/machines/101.env`（HOST / REGISTRY / BUILD_HOST ×3） | 3 | **保留** | 101 为机器声明面实体（改绑≠删机）；此后治理 101 经显式 `--machine 101` |
| A2 单测 fixture | `skills/and-machine-manage/tests/{addressing,floor,image-name-align,owner-gate}.test.sh` | 15 | **保留（fixture）** | 各测试自带 `HOST=` 导出 / 字符串字面量，**不读指针**，对 active 翻转不敏感 |
| A3 历史证据 | `dev-notes/{governance,requirements,test-plans,test-reports}/**` | ~60 | **保留（历史证据不改）** | 证据记录当时事实；AGENTS-docs 历史面不变更原则 |
| A4 归档工作台 | `openspec/changes/archive/**` | ~20 | **保留（归档只读）** | 已归档 change 是历史决策记录 |
| A5 安装副本 | `.opencode/skills/and-machine-manage/tests/*`（同 A2 的安装副本） | 15 | **保留（随源，副本同步机制管）** | 与 `skills/` 源同判；manifest/副本同步归属既有机制 |

## 二、机器名 / 指针假设命中与裁决

| 落点 | 命中 | 裁决 |
|------|------|------|
| `skills/and-machine-manage/scripts/**`（machine.sh / common.sh / act / check / observe / provision / retire） | `machines/active` 均为**动态读取**（`am_machine_name`） | 无假设，符合设计 |
| `skills/and-machine-manage/tests/owner-gate.test.sh:138` | 测试把 `.opencode/machines/101.env` 当 **fixture 输入**（剥离 `OWNER_GATE` 后复制进临时仓） | **保留**——按名直读、非指针读取；`101.env` 保留故测试成立。备注：若未来移除 `101.env` 需同步改此测试（登记为观察项，不在本 change 处理） |
| `skills/and-machine-manage/tests/provision-dag.test.sh:17` | 注释提及 101.env 注入面 | 注释，同上保留 |
| `skills/and-env-ready/**`、`skills/and-env-tidy|admit|qualify/SKILL.md` | 均为指针语义描述 | 无假设 |
| `deploy/` `norms/` `docs/` `cli/` | **零命中** | 生产面无机器绑定 ✓ |

## 三、遗留观察项（不在本 change 处理）

1. `owner-gate.test.sh` 对 `101.env` 的文件名级依赖（见 A2/C 类备注）。
2. `agents-defaults.yaml` 自登记的既有重复（`netprep_*` 与 `dns_fallback` 三处同值）——与本 change 无关。

## 四、检索命令留痕

```
git grep -n "192\.168\.56\.101"
git grep -n -E "machines/active|active.*101|101.*active" -- '*.sh' '*.py' '*.md' ':!dev-notes' ':!openspec'
git grep -n -E "machines/101|101\.env" -- '*.sh' '*.py' '*.yaml' ':!dev-notes' ':!openspec/changes/archive'
git grep -n "192\.168\.56\.101" -- deploy/ norms/ docs/ cli/   # 空
```
