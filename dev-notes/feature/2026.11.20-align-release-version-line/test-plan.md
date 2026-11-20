# 迭代测试计划：align-release-version-line

本文件按 `skills/_shared/templates/dev-notes/test-plan.md` 模板结构填写（三段契约；受众：机器读面 = 骨架 fence 含 test-stances 表态段，人读面 = 正文，交接面 = 无）。外层骨架 fence 用 4 反引号，内层 test-stances 为 3 反引号。

````markdown
# 迭代测试计划：align-release-version-line

- 分支：feature/align-release-version-line
- 批次：2026.11.20

## 覆盖取舍

- 本轮改动集中在 `norms/` 文本、`docs/` 页面与页脚、`openspec/config.yaml` 与 git tag；无运行时代码、无入口动词、无部署面变更。
- 三层（unit / systest / e2e）均无被测行为：发布语义与页脚是文本规则，tag 是 git ref；改它们不改变 `skills/_shared` 脚本逻辑，也不改变 `deploy/deploy.sh` 动词。
- 静态面：`check_norms`（规范元数据 / 引用 / 模态）、`check_docs`（docs 地图与链接）、`check_skill_contracts`（skill 契约 / 旧名）、声明面 `shell-syntax`（`bash -n`）。
- 覆盖映射（需求 → 验证面）：R-1 / R-6 → `check_norms` + 三处规则文本抽查；R-2 / R-3 → `check_docs` + 页脚分布与 `3.x` 零命中统计；R-4 → `check_docs` + yaml 解析 + 表行抽查；R-5 → `git rev-parse` / `git tag -l` / `git ls-remote` 与目标机 `git tag -l` 核对。

## 分层表态

```test-stances
layer_stances:
  - layer: unit
    stance: not_needed
    reason: "无运行时代码与脚本逻辑改动：只改 norms/docs/config 文本与 git tag；unit 层被测单位（andops / cli）的执行行为不变"
  - layer: systest
    stance: not_needed
    reason: "无入口动词与部署面变更：deploy.sh 与 deploy/tests 零改动；静态检查由声明面 shell-syntax 承担"
  - layer: e2e
    stance: not_needed
    reason: "零工作负载项目、无集群行为变更：镜像清单为空，环境层无被测对象"
```

## 通过标准

- `check_norms.py .` / `check_docs.py .` / `check_skill_contracts.py` 均 rc=0。
- docs 页脚分布 = 1.3.0 ×27 / 1.2.0 ×4 / 1.0.0 ×1；docs 全域 `3.x` 零命中；活跃面（排除归档 / 历史迭代 / `.dsh` / `temp`）`3.x` 只剩任务编号类注释。
- `git rev-parse` 三个新 tag 的 peeled commit 与旧名原提交逐一相等；本地与远端 tag 列表仅 `1.0.0` / `1.1.0` / `1.2.0`；目标机 bare 仓 tag 集合同步（或记录未观测依据）。
- `openspec validate align-release-version-line --strict` 通过。
- 声明面 `shell-syntax` 静态检查证据 `test-reports/latest/checks/shell-syntax.json` 为 pass 且指纹与当前树一致。
````
