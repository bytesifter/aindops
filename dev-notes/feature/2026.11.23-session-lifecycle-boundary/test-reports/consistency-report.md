# change↔代码一致性核对报告（2026.11.23-session-lifecycle-boundary）

- 核对对象：`demarcate-host-native-boundary`（第 3/4 门携带集口径，本步重取）
- 判定档位（profile）：`delivery`
- **可复核 CRITICAL 数：0**

## CRITICAL

（无——无可复核位置的 CRITICAL finding）

## WARNING

| finding | 判定依据 |
|---|---|
| proposal.md「Impact·测试（待 design 裁决）」预留言与实际（守卫已立）存在措辞残留 | 无位置证据（预留言已被 design D4 落地覆盖，非行为差异）；记账继续 |

## SUGGESTION

| finding | 判定依据 |
|---|---|
| 台账承接本迭代的 4 行中仅 D-31 立为 change；F-95 / F-151 / D-19 承接行在本轮结转（后续逐个派发立 change） | 无位置证据（台账面事实，承接关系见 `dev-notes/issues.md` / `backlog.md` 承接列）；记账继续 |

## 核对明细（声明 ↔ diff 双向）

| 声明（proposal What Changes） | 实况（diff `67aa675b`） | 判定 |
|---|---|---|
| 新增 `skills/_shared/references/host-boundary.md`（表头法 / 触达区 / 非触达区 / 槽位消费映射 / 策略参数禁入表） | 文件新增；§一 §二 §三 §四 §五 §六齐备 | 一致 |
| compatibility.md §4 展开为指针 + 触达区行名摘要 | 「宿主边界展开」段落地，只列行名 | 一致 |
| lifecycle-object-contract A/B 表 §锚指针注记 | A 表 / B 表引言各增指针句；页脚 0.5 | 一致 |
| 行集守卫 `check_host_boundary_rows.py`（D4 两态 + 格值双口径） | 脚本落地，正负样例自证 | 一致 |
| 副本 `.dsh/skills/` copy-sync 同步 | 3 文件镜像，`check_skill_copy_sync` 0 不一致 | 一致 |
| `skip_specs: true` | `.openspec.yaml` 声明 | 一致 |
