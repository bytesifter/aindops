# 迭代需求：2026.11.13-machine-pinning-guard

```markdown
# 迭代需求：2026.11.13-machine-pinning-guard

- 分支：feature/machine-pinning-guard
- 批次：2026.11.13

## 需求清单

- R-1 change 工件机器取值声明面化：机器是运行时输入（真值 = 声明面 `machines/active`），change 工件对机器的表述须按三态口径约束（未来动作写机制 / 历史事实带日期 / 指针主题 change 豁免），并以机械信号（advisory）+ 准出门禁自查双通道承接。
- R-2 机器指针文件格式对齐：`machines/active` 允许 `#` 注释行（指针含义自述），解析器按「忽略注释行后取唯一非空行」读取，空 / 全注释 / 多非空行仍报畸形。

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 规范缺口现网已踩（myagent 在途 change 因指针翻动退化为过期指令，改写污染完成度语义）；修复成本低、影响面为措辞约束 + advisory 字段 |
| R-2 | P1 | 现网矛盾（myagent 指针文件带注释，检查器每轮报「非单行」note）；解析器一处改动收口 |

## 判据摘要

- R-1：`norms/AGENTS-deploy.md` §九 含三态口径条文且 `check_norms.py` 无新增违规；`worktree_merge_check.py` 输出含 `machine_pinning` 字段（正例报条目 / dated 标注 / 白名单豁免 / fail-open 不改 allowed，pytest 用例覆盖）；qualify 随包标准含自查项与报告环境快照（契约守卫通过）；myagent 真实文本夹具双向验证与 design D5 一致。
- R-2：带注释指针文件解析出机器名且无 note；单行形态行为不变；空 / 全注释 / 多非空行仍报畸形 note 且含格式修复指引（pytest 用例覆盖）；myagent 检出实跑 note 消失。

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| myagent 等目标项目 | 经 `and update` 分发新随包标准后，存量 change 工件的机器名措辞按 §九 三态口径迁移（使用方节奏） | 否 | 无（使用方行为，无契约变更） |
```
