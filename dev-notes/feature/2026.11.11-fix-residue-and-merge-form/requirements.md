# 迭代需求：2026.11.11-fix-residue-and-merge-form

- 分支：feature/fix-residue-and-merge-form
- 批次：2026.11.11

## 需求清单

- R-1 依赖**真实仓**的机器声明面解析点改按声明面解析：`registry-ui-surface` 的默认 `MACHINES_DIR` 与 `owner-gate` 的真实仓机器 env 读取，都在 `.opencode` / `.dsh` 两种面下成立，且保留 `AM_RUI_MACHINES` 覆盖口。
- R-2 过期文案面中立化：`deploy/project.yaml` 头注、`.dsh/machines/{101,115}.env` 头注、`observe-readonly.test.sh` 失败提示不再把 `.opencode` 写成唯一面。
- R-3 准入合并形态可机械判定：新增共享判定器，回答「HEAD 是否 `--no-ff` 合并提交、两父是否正确」「已入主干的 feature 是否留下对应合并提交」，判定只读、退出码三档、不可判不当作通过。
- R-4 准入编排接上判定：合并前 precheck、合并后 postmerge、归档前历史形态判定；形态异常 [必须] 停（不回收 / 不归档 / 不收口 / 不发布），合并结果列记形态事实与合并提交 SHA。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 当前 master 集成验证的 systest red 项即此；不修则整条验证链无法全绿 |
| R-2 | P1 | 不阻塞运行，但旧面文案持续把后人引到错误位置，属迁面残留的主要扩散源 |
| R-3 | P0 | F-05 的绕过已实发；没有机械事实面，准入链的自述不可审计 |
| R-4 | P0 | 判定器不接进编排就只是库；归档「补票」通道必须由编排层堵住 |

## 判据摘要

- R-1：Git Bash 下 `bash skills/and-machine-manage/tests/registry-ui-surface.test.sh` 与 `owner-gate.test.sh` 在 `.dsh` 面 0 fail；`AM_RUI_MACHINES` 指向临时目录时覆盖仍生效；`rg 'ROOT}/\.opencode/machines|REPO}/\.opencode/machines' skills/*/tests` 0 命中。
- R-2：`rg '\.opencode/machines' deploy/project.yaml .dsh/machines/101.env .dsh/machines/115.env skills/and-machine-manage/tests/observe-readonly.test.sh` 0 命中；`check_skill_contracts.py` 退出 0。
- R-3：`python -m pytest skills/_shared/tests/test_worktree_merge_form.py -q` 全绿（八例覆盖 no-ff / ff / 单提交 / 第二父错 / before 被移动 / 历史 ok / 历史 FF / 不可判）；CLI 退出码 `0`（pending / already_merged / ok）、`1`（invalid / bypassed）、`2`（undecidable）。
- R-4：`integration-standards.md` §四含 before / feature 记录 → precheck → merge → postmerge 顺序与停纪律，§五含归档前历史判定；`integration-report.md` 合并结果列含 `形态 ok` / `形态异常(<reason>)`；临时仓演练两条路径输出与 design D6 期望逐字段一致；`check_skill_contracts.py` 退出 0。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
