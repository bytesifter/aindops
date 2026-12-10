# Tasks

## 1. 勘察（迁移前置）

- [x] 1.1 全仓 grep `dev-notes/host` 路径引用（含 `windows-frontdoor`、`ledger.jsonl`、`result.json`、`suggestions.json`、`.sql` 文件名），产出「host 路径引用清单」并标注哪些属冻结文档；验证：清单覆盖每处命中，冻结项单列
- [x] 1.2 确认本机 hostname 与既有目录一致（`$env:COMPUTERNAME` vs `LAPTOP-54A5IK37`）；验证：一致，否则先裁决目录归属

## 2. 规范与取值面

- [x] 2.1 `norms/core/AGENTS-docs.md` §1.8 的 host 条补内部结构树（`runs/` + 主题文档 + 台账副产物）与判据句，并写明 `runs/` 内按文件名时间戳区分实例属本层豁免；验证：四类对象各有唯一落点、豁免句显式成文
- [x] 2.2 `norms/agents-defaults.yaml` `layout.dev_notes` 的 `host/` 子树同步同树；验证：与 §1.8 树同形同词
- [x] 2.3 `dev-notes/README.md` 若列出 host 内部形态则同步；验证：无过时描述残留

## 3. 存量归位（内容不动，只迁位置）

- [x] 3.1 23 份 `YYYYMMDD-HHMMSS.md` 迁入 `runs/`（`git mv`）；验证：`runs/` 内 23 份、`<hostname>/` 根下 0 份时间戳 md
- [x] 3.2 核对 `<时间戳>-<动作>.sql` 落点：实测原已在 `rollback/` 子目录（此前 `-Recurse` 统计误作平铺），**零迁移**，规范落点按实况定为 `rollback/`；验证：`rollback/` 内 2 份、根下 0 份
- [x] 3.3 `dev-notes/host/windows-frontdoor/frontdoor-nginx.md` → `dev-notes/host/LAPTOP-54A5IK37/windows-frontdoor.md`，删除空目录；验证：新址存在、旧目录不存在、内容逐字未变
- [x] 3.4 复核 1.1 清单中的旧路径引用；验证：非冻结引用全部改指向新址，冻结引用记因入报告

## 4. 校验

- [x] 4.1 跑 `check_docs.py` + `check_norms.py`；验证：rc=0
- [x] 4.2 结构自检：`dev-notes/host/` 顶层只剩主机名目录；每主机目录内只有 `runs/` + 主题 md + 台账副产物；验证：逐目录列举核对
