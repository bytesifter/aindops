# Tasks

## 1. 规范条款（norms/AGENTS-test.md）

- [x] 1.1 测试过程章节新增「现场恢复」义务条款：测试用例在共享环境物化的派生对象（ns 等）用例退出前 [必须] 经入口回收（指针引用 `norms/AGENTS-deploy.md` §三 recycle 与 §3.2 判据），或声明由既有机制收管（如 Job `ttlSecondsAfterFinished`）；条款落在测试过程节，[禁止] 复述回收语义（design D1）。验证：`python skills/_shared/tests/check_norms.py` 通过（引用格式 / 元数据 / 引用化），人工复核条款含 §锚指针
- [x] 1.2 更新 `norms/AGENTS-test.md` 文件尾「最后更新 / 版本」元数据。验证：check_norms.py 元数据项通过

## 2. 契约测试实现修复（deploy/tests/entry-contract.test.sh）

- [x] 2.1 (6d-a) 用例清理本地迭代目录处补 `bash "${ENTRY}" recycle --env test --branch "${D6D_BRANCH}" >/dev/null 2>&1 || true`（对齐 (6i) L897 先例，弱化写法不阻断断言，design D2）。验证：`bash -n` 通过且 grep 到该行
- [x] 2.2 (6d-b) 用例同款补 `recycle --env test --branch "${D6M_BRANCH}"`。验证：同 2.1 口径
- [x] 2.3 全仓静态检查声明消费一遍（本改动在 `shell-syntax` 检查范围内）。验证：`bash -n deploy/deploy.sh deploy/tests/*.test.sh skills/*/tests/*.test.sh` rc=0

## 3. 真机验证（101，design D3）

- [x] 3.1 真机（有 kubectl 环境）跑一轮 `deploy/tests/entry-contract.test.sh`。验证：套件 rc=0 且 `pass>0, fail=0`；执行前后 101 上 `kubectl get ns | grep -c contract` 计数差 = 0（实测：pass=155 fail=0，ns 29→29，两轮独立复现）
- [x] 3.2 (6) e2e 用例漏出核查：同轮实测是否新增裸 `andops-contract-<epoch>` ns；有漏则同款补 `recycle --env test --branch "${BRANCH}"`（验证同 2.1 口径 + 复跑 3.1），无漏在本任务勾选时记录「未漏」结论（实测：两轮真机验证 contract ns 零新增、存量无裸 `andops-contract-<epoch>` → **未漏**，(6) 无需改动）
- [x] 3.3 测试证据按 `norms/AGENTS-test.md` §3.2 与 `norms/AGENTS-docs.md` §1.8 归档至迭代内 `test-reports/`。验证：证据文件存在且含 ns 计数差事实（`entry-contract-direct.log` + qualify-report 偏差记账）

## 4. 收口

- [x] 4.1 分支收口走 and-feature-qualify（合入 master 解决冲突、经标准部署入口验证、分层测试、推送）。验证：qualify 产物齐全（合并门禁 allowed=True；qualify-report.md + consistency-report.md + 分层证据随分支提交）
- [x] 4.2 master 侧准入收口走 and-feature-admit（合并门禁、归档）。验证：change 归档完成

## Workflow follow-up

（以下为依赖合入完成后的一次性动作，不计入本 change 实现进度，design D4 时序）

- 101 存量清扫：实测 `kubectl get ns | grep contract` 清单（执行时点快照入报告）→ 逐分支经入口 `recycle --env test --ns <ns> --branch <分支>` 显式指认形态回收（`norms/AGENTS-deploy.md` §三）→ 验证：四态报告「已回收/已不存在」全覆盖且零「删除失败」，终态 `kubectl get ns | grep -c contract` = 0；报告归档 governance 收容（`norms/AGENTS-docs.md` §1.8）
- 若清扫后仍现新增 contract-* ns（其它会话自带旧版入口继续生产）：在 `dev-notes/issues.md` 台账登记并转人工协调该会话升级，[禁止] 反复无脑清扫
- 115 无存量（2026-11-13 实测 0），无需纳入；115 开机慢（`systemd-networkd-wait-online` drop-in 指定未插线的 eno1）为独立机器域 service 修复，走 and-machine-manage，不属本 change
