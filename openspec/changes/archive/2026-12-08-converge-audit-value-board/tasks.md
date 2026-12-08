# Tasks

## 1. 判据层（`audit-standards.md`）

- [x] 1.1 定名与产品面：将标题改为「在途价值判定标准」，在 §一 写明「在途 = 未完成 × 活跃 / 价值 = 逐个对象判值不值得 / 在途 ≠ 值得」；§四 开头注明 E 清单只进附录对账清单、不进结论页。验证：`python -c "from pathlib import Path; t=Path('skills/aind-worktree-audit/references/audit-standards.md').read_text(encoding='utf-8'); assert '在途价值判定标准' in t; assert '在途 ≠ 值得' in t; print('OK')"` 通过。
- [x] 1.2 措辞与象限：在 §3.3 写明「值得？= 否」的行仍留在在途看板，去向为「裁决 / 弃坑候选」；补一条术语纪律：正面侧统一用「值得 / 推进」，[禁止] 用「有价值对象 / 无价值对象 / 都有价值」等集合表述。验证：`python -c "from pathlib import Path; t=Path('skills/aind-worktree-audit/references/audit-standards.md').read_text(encoding='utf-8'); bad=[l for l in t.splitlines() if any(w in l for w in ('有价值对象','无价值对象','都有价值')) and '[禁止]' not in l]; assert not bad, bad; print('OK')"` 通过（禁用词只允许出现在 [禁止] 行）。
- [x] 1.3 §七 报告口径：结论页由四块改为三块（头条 / 只读声明 / 动词要点），删除「残留清单」小节与残留动作词；把「残留清单」的列语义迁入 §七.3 证据附录「对账清单（E1-E4 / ns / 镜像）」；补 `#`（在途 / 待确认）与 `R#`（对账）两个编号段、`R#` 不要求结论页回指、零残留保留节与 0 条陈述；同步更新排版禁令（结论页 [禁止] 出现残留动作词 / 残留计数 / 对账表）。验证：`python -c "from pathlib import Path; t=Path('skills/aind-worktree-audit/references/audit-standards.md').read_text(encoding='utf-8'); assert '### 残留清单' not in t; assert '对账清单（E1-E4 / ns / 镜像）' in t; assert 'R#' in t; print('OK')"` 通过。

## 2. 结构层（`worktree-audit-report.md`）

- [x] 2.1 模板结构：结论页改为头条 / 只读声明 / 动词要点三块，头条去掉「残留 x 条」；删除 `### 残留清单`；证据附录按 `### 在途证据` / `### 对账清单（E1-E4 / ns / 镜像）` / `### 待人工确认` / `### 口径与记因` 组织，对账清单列 `R# | 判据 | 对象 | 它是什么 | 处置 | 交谁 | 复核`，在途证据表保留在途行 `#` 编号。验证：`python -c "from pathlib import Path; t=Path('skills/_shared/templates/worktree-audit-report.md').read_text(encoding='utf-8'); assert '### 对账清单' in t; assert '### 在途证据' in t; assert '### 残留清单' not in t; assert 'R#' in t; print('OK')"` 通过。
- [x] 2.2 模板填写规则与元数据：更新受众三面声明（结论页只答三问 / 对账清单在附录）、地址下沉、零残留节写法、`#` / `R#` 编号纪律；版本记录追加 2026-12-05 条目；保持 fence 外受众面声明行不删。验证：`python skills/_shared/tests/check_skill_contracts.py` 退出 0（I8 模板受众声明），且上述结构断言仍通过。

## 3. 编排层与镜像（`SKILL.md` + `.dsh`）

- [x] 3.1 `SKILL.md`：description 改为「在途价值看板（单产品）」，正文首段与「标准权威源」同步；将「环境盘点扩面（2.x）」改写为「残留对账面（只入附录）」——残留对象 / 候选清单 / 报告分节只落附录对账清单；义务·报告与 Step 6 / Step 7 改为「先转录附录（含对账清单）→ 后写结论页（三块）」；版本 0.5.3 → 0.6.0 并追加版本记录。验证：`python skills/_shared/tests/check_skill_contracts.py` 退出 0；`python -c "from pathlib import Path; t=Path('skills/aind-worktree-audit/SKILL.md').read_text(encoding='utf-8'); assert '在途价值看板' in t; assert '对账清单' in t; print('OK')"` 通过。
- [x] 3.2 镜像同步：将 `.dsh/skills/aind-worktree-audit/SKILL.md`、`.dsh/skills/aind-worktree-audit/references/audit-standards.md`、`.dsh/skills/_shared/templates/worktree-audit-report.md` 更新为与源一致。验证：`python skills/_shared/tests/check_skill_copy_sync.py` 输出 0 处不一致。

## 4. 集成校验与文档影响

- [x] 4.1 守卫与结构回归：依次跑 `python skills/_shared/tests/check_skill_contracts.py`、`python skills/_shared/tests/check_skill_copy_sync.py`、`python skills/_shared/tests/check_contracts.py`、`python skills/_shared/tests/check_report_schema.py --type qualify`，均退出 0；再跑 `openspec validate converge-audit-value-board` 通过。
- [x] 4.2 范围与文档影响核对：`git status --short -- skills/aind-worktree-audit skills/_shared/templates/worktree-audit-report.md .dsh/skills/aind-worktree-audit .dsh/skills/_shared/templates/worktree-audit-report.md` 只出现 6 份触碰文件；文档侧豁免成立——`Test-Path 'docs/architecture/lines/environment.md'` 返回 `False`，`git log --oneline -1 -- docs/architecture/lines/environment.md` 指向删除提交 `6b537f36`，故本 change 不生成 `docs/` 任务、不在 feature 侧改台账证据列。
