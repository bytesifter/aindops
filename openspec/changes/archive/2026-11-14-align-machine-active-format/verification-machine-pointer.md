# 验证留痕：机器指针双现场回归（Task 3.1）

日期：2026-11-13 · 实现：`skills/_shared/worktree_merge_check.py` `_machine_pointer` 过滤解析

## 命令

```python
import sys, json
sys.path.insert(0, r'skills\_shared')
import worktree_merge_check as m
for name, p in [('myagent', r'D:\code\myagent'), ('andops_wt', <本 worktree>)]:
    r = m.judge(p)
    # 取 reverify.machine_pointer 与 notes 中含「机器指针」的条目
```

## 输出

```json
{
 "myagent": {
  "machine_pointer": "115",
  "machine_notes": []
 },
 "andops_wt": {
  "machine_pointer": "101",
  "machine_notes": []
 }
}
```

## 结论

- myagent（`.dsh/machines/active` = 3 行 `#` 注释 + `115`）：解析出 `115`，机器指针 note 为空——此前每轮「机器指针畸形（非单行）」note 消失；
- andops worktree（单行 `101`）：解析无变化——单行兼容回归锚成立。

单测面：`python -m pytest skills/_shared/tests/test_worktree_merge_check.py` 全量 105 passed（含 3 个新格式用例）。

> 归位说明：本仓活跃迭代目录尚未建立（迭代三件套由 and-feature-qualify 编排），本留痕暂存 change 工作台，qualify 收口时将引用 / 归位至迭代 `test-reports/`。
