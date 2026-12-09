# Tasks

## 1. 取值面

- [ ] 1.1 `norms/agents-defaults.yaml` 新增 `admission:` 段：`lightweight` 下含 `paths`（`docs/` / `articles/` / `dev-notes/`）、`exclude`（台账四册与 `dev-notes/ledger/`）、`max_files: 3`、`max_changed_lines: 60`、`trailer: Lightweight-Channel`；验证：yaml 可解析（`python -c "import yaml,pathlib;yaml.safe_load(pathlib.Path('norms/agents-defaults.yaml').read_text(encoding='utf-8'));print('ok')"`）且 `python skills/_shared/tests/check_no_loose_defaults.py` rc=0

## 2. 守卫实现（TDD 配对）

- [ ] 2.1 **编写测试** `skills/_shared/tests/test_check_lightweight_channel.py`：用例覆盖——① 合规提交（trailer + 白名单 + 阈值内）rc=0；② 缺 trailer rc=1；③ trailer 理由为空 rc=1；④ 触碰路径越白名单 rc=1；⑤ 触碰排除面（`dev-notes/issues.md`）rc=1；⑥ 文件数超阈值 rc=1；⑦ 行数超阈值 rc=1；⑧ 含 `norms/**` 或 `skills/**/SKILL.md` rc=1；验证：`python -m pytest skills/_shared/tests/test_check_lightweight_channel.py -q` 全绿（实现前应红）
- [ ] 2.2 **实现** `skills/_shared/tests/check_lightweight_channel.py`：参数 `--commit`（缺省 `HEAD`，读 `git show --format=%B` 与 `--numstat`）；输出 JSON `{ok, findings, trailer, files, changed_lines}`；退出码 0/1；验证：2.1 测试转绿，且对当前 HEAD（非通道提交）应 rc=1 或明确 skip 语义
- [ ] 2.3 边界：空提交 / 非 git 目录 / `admission:` 段缺失三种输入返回明确 JSON（不抛栈）；验证：`--commit ""` rc 为 2 或明确错误 JSON

## 3. 判据正文

- [ ] 3.1 `norms/flow/AGENTS-workbench.md` §一 在「适用场景」之后追加三条：负向面清单（纯措辞修订 / 单文件文档修正 / 配置值调整 / 注释与排版）、规模阈值（`≤ 3` 文件且 `≤ 60` 行且触碰路径 ⊆ 白名单）、免开通道（trailer 留痕 + 守卫四项，指向 `check_lightweight_channel.py`）；验证：`python skills/_shared/tests/check_norms.py .` rc=0，且 `grep -c 'Lightweight-Channel' norms/flow/AGENTS-workbench.md` ≥ 1
- [ ] 3.2 `norms/core/AGENTS-project.md` §5.3：`[禁止] 直接向 master 提交开发工作` 行后补「『开发工作』= 触碰行为契约 / 部署面 / 规范正文的改动；文档措辞类改动按 `./norms/flow/AGENTS-workbench.md` §一 轻量通道处置」；验证：`check_norms.py .` rc=0 且两文件互指锚可达（`check_anchor_resolves` 无 error）
- [ ] 3.3 两章各自更新元数据尾（最后更新 / 版本 +1）：验证：`check_norms.py .` 的 `norm-metadata` 无 error

## 4. 集成验证

- [ ] 4.1 全量守卫绿：`check_norms.py .`、`check_norm_map.py .`、`check_skill_contracts.py`、`check_no_loose_defaults.py`、`check_bom_free.py` 均 rc=0；新单测全绿
- [ ] 4.2 判据自洽回归：构造一笔违规样例（改 `norms/` 两文件 + 带 trailer）→ 守卫 rc=1；构造合规样例（改 `docs/` 一文件 5 行 + trailer）→ rc=0；验证：两次实跑输出与 §一 三条判据逐条对应
- [ ] 4.3 与 D-35 一致性：确认 `admission:` 与 `triggers:` 两段都住 `agents-defaults.yaml` 且路径口径一致（同一 `dir/` 前缀语义）；验证：`grep -n 'admission:\|triggers:' norms/agents-defaults.yaml` 各 1 处，两段 `paths` 前缀语义对照无冲突

## Workflow follow-up

- 本批三个 change 齐备后，由迭代 README 页脚声明 `**change 清单**`。
- 本 change 落地后，`AGENTS-workbench.md` §一 的轻量通道应由 `aind-feature-qualify` / `aind-feature-admit` 的准入读面引用（不在本 tasks 改 skill 正文，属后续消费接入）。
- 归档前按项目准出 / 准入链执行（本 tasks 不承载收口指派）。
