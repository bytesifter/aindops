# 迭代需求：align-release-version-line

本文件按 `skills/_shared/templates/dev-notes/requirements.md` 模板结构填写（三段契约：fence 外说明不参与判据；fence 内为骨架）。受众三面：机器读面 = 骨架 fence（`docs_triad` 门禁机械读取）；人读面 = 正文；交接面 = 无。

```markdown
# 迭代需求：align-release-version-line

- 分支：feature/align-release-version-line
- 批次：2026.11.20

## 需求清单

- R-1 产品版本语义：产品 tag `v<主>.<次>.<补>` 的主 = 产品代际、次 = 代际内发布、补 = 修复；破坏性变更由契约版本（端口 / skill 契约）承载，[禁止] 用产品主号代替兼容性声明
- R-2 docs 页脚 = 产品版本：`docs/**` 页脚 `**版本**` 写该文档生效的产品版本（三段），语义 = 最后一次内容变更所属的发布；32 份按 1.3.0 / 1.2.0 / 1.0.0 落位
- R-3 docs 代际标签归 1.3：`docs/README.md` 标题与状态列、其余 3.x 表述、`system-model.md` §10 以 1.2 / 1.3 重述
- R-4 版本线总表与映射：`docs/architecture/compatibility.md` §7 列产品 / 端口 / skill 契约 / CLI 四条版本线与新旧 tag 映射；`openspec/config.yaml` context 记发布版本事实
- R-5 tag 重打与旧名清除：建 annotated `1.0.0` / `1.1.0` / `1.2.0` 指向原提交，旧名 `v1.0` / `v1.1` / `v2.0` 本地与远端删除；目标机 bare 仓 tag 集合同步
- R-6 版本字段分派与术语：根 `AGENTS.md` §六.2 版本格式按产物类型分派，`AGENTS-docs.md` §1.4 增 docs 页脚规则，`AGENTS-glossary.md` 改写「文档版本 / 发布版本」

## 优先级

| 序号 | 优先级 | 依据 |
|------|--------|------|
| R-1 | P0 | 发布语义是整套版本表达的判据源；不改则 tag / 页脚 / 规范三者继续互相矛盾 |
| R-2 | P1 | 页脚是读者最常看到的版本信号；不改则「产品是 1.x」在文档层不成立 |
| R-3 | P1 | 3.x 标签是当前最显眼的错误代际；活产物标签会随换代腐烂（6 份契约仍写 2.x 为证） |
| R-4 | P1 | 四条版本线不落表，兼容性承诺与产品版本会再次混同 |
| R-5 | P0 | tag 是发布身份；旧名不删则 tag 列表继续写 2.0，版本线归位不成立 |
| R-6 | P1 | 元数据规则是页脚语义的上游；不分派则 docs 三段版本与宪法 x.y 冲突 |

## 判据摘要

- R-1：`norms/AGENTS-project.md` §5.3 含「产品代际」「契约版本」「annotated」；`check_norms.py .` rc=0
- R-2：docs 页脚分布 = 1.3.0 ×27 / 1.2.0 ×4 / 1.0.0 ×1；无 3.0 / 3.1 / 2.0 / 2.1 / 1.0 / 0.1 取值
- R-3：`docs/**` 内 `3.x` 零命中；`check_docs.py .` rc=0
- R-4：`compatibility.md` §7 含四条版本线与三条映射；`openspec/config.yaml` 解析通过且 context 命中「1.3.0」
- R-5：三个新 tag 的 peeled commit 与旧名原提交逐一相等；本地与远端 tag 列表仅三个新名；目标机 bare 仓 tag 集合同步或记录未观测依据
- R-6：`AGENTS.md` §六.2 含两条分派；`AGENTS-docs.md` §1.4 含「最后一次内容变更所属的发布」与「打 tag 前」；`AGENTS-glossary.md` 条目带 §1.4 / §5.3 锚；`check_norms.py .` rc=0

## 下游承接项

| 对象项目 | 要改什么 | 是否 BREAKING | 归属下游 change |
|----------|----------|---------------|-----------------|
| 已装 and-* 的宿主项目 | `and update` 取到新的发布语义与版本字段规则；本轮无强制迁移，行为不变 | 否 | 无（分发面承接，非 change） |
```
