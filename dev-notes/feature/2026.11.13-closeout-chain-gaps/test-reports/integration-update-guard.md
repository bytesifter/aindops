# 集成验证：update 宿主守卫（guard-update-host-targets 6.1）

执行方式：临时项目（`.tmp-guard`）+ 本 worktree 的 `node cli/bin/and.js`，`--no-register` 隔离登记表；跑完即删临时目录。

## 场景与实测输出

| # | 命令 | 期望 | 实测 |
|---|---|---|---|
| 1 | `init --target dsh` | 装 dsh 面 | ✓ `部署清单：已写入 .dsh/.andops-manifest.json` |
| 2 | `update`（缺省） | 只更 dsh，不新建 opencode | ✓ `宿主 dsh：` … `结果：unchanged`；`.opencode` 不存在 |
| 3 | `update --target opencode` | 拒绝（[禁止] 借 update 安装） | ✓ 退出 1，stderr：`目标未安装 opencode 面：update [禁止] 安装新宿主。如需安装：先移除现有 .dsh/ 声明面，再 and init --target opencode` |
| 4 | 手工把 manifest targets 改回 `["opencode","dsh"]` 后 `update --prune-targets` | targets 收敛为 `["dsh"]` | ✓ `targets -> [dsh]`；manifest 读回 `["dsh"]` |
| 5 | prune 后 `.opencode` | 仍不存在（未复活） | ✓ `False` |

## 结论

- **缺省 update 不再遍历死 target**（D1）；
- **显式缺失 target 被拒绝且零写入**（D2）；
- **prune 收敛生效且幂等**（D4，幂等由 `update-targets` 单测重复第二次断言覆盖）。

复跑命令（可重现）：

```bash
mkdir -p .tmp-guard && cd .tmp-guard
node ../cli/bin/and.js init --repo .. --target dsh --yes --no-register
node ../cli/bin/and.js update --repo .. --yes --no-register
node ../cli/bin/and.js update --repo .. --target opencode --yes --no-register   # 期望 exit 1
# 手工写 targets=["opencode","dsh"] 后：
node ../cli/bin/and.js update --repo .. --prune-targets --yes --no-register
```
