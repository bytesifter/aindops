# 引用面核查基线（任务 1.1 · 2026-10-25）

- 核查命令：全仓 grep `orphan-reclaim|reclaim\.py`（ripgrep）
- 核查时点：任务 2.x 执行前（HEAD 5c757bf，happy-cactus worktree）

## 命中分类（40 行命中，按文件归类）

| 类别 | 文件 | 处置预期 |
|------|------|---------|
| ③ 待删对象本体 | `scripts/opencode-orphan-reclaim/`（reclaim.py / README.md / report-template.md） | 任务 2.1 删除 |
| ③ 待删对象本体 | `.gitignore:31`（配套注释行；:32 为 `/plan.json` pattern，无关键词命中） | 任务 2.2 删除 |
| ③ 待删对象本体 | `dev-notes/analysis/ai-native-practice/README.md:167`（演化债表第 5 行） | 任务 2.3 摘除 |
| ① 证据快照（不动） | `dev-notes/governance/*.md`（13 个文件，含 `20261017-172339-opencode-orphan-reclaim.md` 本体） | 保留 |
| ① 证据快照（不动） | `dev-notes/test-reports/fix-worktree-orphan-residue/consistency-report.md` | 保留 |
| ② 本 change 目录 | `openspec/changes/remove-orphan-reclaim-tool/`（proposal / design / tasks / README） | 随 change 生命周期 |

## 零命中确认

- `skills/`：0 命中
- `openspec/specs/`：0 命中
- `docs/`：0 命中

## 回归判据（任务 3.1）

复跑同命令后：①②类命中不变（增量 = 0）；③类三处全部消失。
