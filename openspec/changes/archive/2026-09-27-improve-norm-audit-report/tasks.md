## 1. references 报告口径（先定操作细则）

- [x] 1.1 在 `skills/audit-norms/references/audit-dimensions.md` 的「报告口径」写入判定板结构（一行结论 + 八维度判定行）与三分区顺序（确证问题区 / 待人工确认区 / 信息·通用项区）；验证：该节含判定板与三区名，顺序明确
- [x] 1.2 写入判定态词表（`通过 / 不通过 / 待确认 / 未验证 / 不适用`）与维度 rollup 规则表；验证：词表与 rollup 表完整，且与 `specs/norm-audit/spec.md` 的规则一致
- [x] 1.3 写入证据强度词表（`确定性 / 语义·明确 / 语义·存疑 / 未验证`）与确证区准入判据（能引到直接覆盖该情形的规范条款、无需延伸解释）；验证：四档证据强度与准入判据均在文中
- [x] 1.4 写入边界声明：判定态为合规状态枚举、证据强度为证据属性，均非严重度 / 优先级分级，保留既有禁令；验证：该声明在「报告口径」内且措辞与 spec 边界 scenario 一致

## 2. SKILL.md 同步

- [x] 2.1 改写 `skills/audit-norms/SKILL.md` 工作流 Step 3：输出「判定板 + 三分区」，finding 逐条格式补「证据强度」字段；验证：Step 3 文本含判定板与三区，finding 格式含证据强度
- [x] 2.2 在 SKILL 八维度表/说明处指向 `references/audit-dimensions.md` 的报告口径，删除与本 change 冲突的旧扁平清单表述；验证：`rg '报告口径' skills/audit-norms/SKILL.md` 命中，且无旧「按维度分组列出问题」式表述
- [x] 2.3 在 SKILL 同步边界声明（判定态 / 证据强度非严重度分级）；验证：SKILL 含该声明，未出现「严重度 / 优先级 / 高·中·低」等分级词

## 3. 集成验证

- [x] 3.1 对本规范体系运行一次 `audit-norms`，确认报告首部有判定板、finding 落入三区且每条带证据强度；验证：实际报告呈现判定板 + 三分区
- [x] 3.2 确认审计只读、未改规范文本；验证：`git status` 仅显示本次 change 目录与 `skills/audit-norms/**` 变更，`AGENTS-*.md` 无改动（注：仓库工作树本就有大量既存未提交改动，改用 mtime 核验：AGENTS-*.md 最后修改 ≤14:08 < 本次 skill 编辑 14:41）
- [x] 3.3 运行机械校验确认规范文本未受影响；验证：`bash .githooks/check-spec-consistency.sh` 输出 `OK: 规范自一致性校验通过`
- [x] 3.4 同步部署副本；验证：`bash skills/audit-norms/sync.sh` 成功，用户级部署副本含新的报告口径

## 4. 收尾

- [x] 4.1 三处口径一致复核（spec / references / SKILL 的判定态、证据强度、rollup 一致）；验证：人工比对无分歧
- [x] 4.2 运行 `openspec validate improve-norm-audit-report`，确认 change 通过校验
