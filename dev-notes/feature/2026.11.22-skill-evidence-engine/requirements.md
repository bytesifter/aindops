# 迭代需求：skill-evidence-engine

- 分支：feature/skill-evidence-engine
- 批次：2026.11.22

## 需求清单

- R-1 门禁指纹判据可解释：证据记录指纹口径（排除面 + 算法），门禁能区分「不可比 / 缺失 / 过期」，且判定器身份绑定 HEAD
- R-2 改门禁的 change 可准入：gate-changing change 有唯一的 bootstrap 通道（分支口径判一次 + 双指纹留痕 + 合并后 master 复核）
- R-3 收口证据合规：C 表按契约闭集产出并挂准出前置；static 批次原始件强制回传；报告骨架与 schema 一致
- R-4 T2 unit 段可解释：unit 前拆上一轮部署，无法拆时记「竞争环境」并标注耗时不可作基准
- R-5 台账写链自洽：`append` 即渲染投影、payload 缺键即拒、断表可机械判、复核入口两侧可达
- R-6 副本同步在 git 侧可见：同步写入不继承源 mtime，准出可机械复核「已同步」
- R-7 携带集剔除幽灵：分支名 / 页脚清单点到未建 change 记 `phantom` 且不参与完成度判定

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P1 | 门禁自指使高价值 change 无法准入（台账 F-93/F-79 前置） |
| R-2 | P1 | 与 R-1 同族，缺它则本迭代自身无法准出 |
| R-3 | P1 | 每轮准出均产出违规件，admit 逐轮返工 |
| R-4 | P2 | 只影响耗时可信度，不阻断链路 |
| R-5 | P1 | 每次台账写动作需人工补渲染，自伤工具链 |
| R-6 | P1 | 合并后 master 可带红，镜像一致性静默失真 |
| R-7 | P2 | 每批准出多一次人判（本迭代实证命中） |

## 判据摘要

- R-1：`fingerprint_scheme` 落证据；口径不同报文「不可比」并打印双方口径与指纹前缀；判定器与 HEAD 不一致即 fail-closed
- R-2：`bootstrap.required=true` 时报告同时含分支口径与 master 口径指纹；合并后 master 侧重裁结论落收口报告
- R-3：`check_lifecycle_object_list.py` 与 `check_report_schema.py` 在准出前置红即停；`runs/` 与目标机集合相等
- R-4：`integration-standards.md` §8.3 序列含 `down` 前置；缺 `down` 时报告记「竞争环境」
- R-5：`append` 成功后投影与事件流逐字一致（无需手工渲染）；缺 `编号` 的 payload 被 schema 拒
- R-6：`local_copy_sync.py` 同步后副本 mtime ≠ 源 mtime 且 `git status` 可见；准出第 12 门复跑绿
- R-7：批次分支实跑 `verdict=complete`，`phantom` 单列可见

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 无 | 无 | 否 | 无 |
