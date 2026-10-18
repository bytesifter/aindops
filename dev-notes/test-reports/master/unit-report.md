# 单元测试报告 master

- 时间：2026-10-18 18:13:43
- 应用：andops
- 分支：master
- 提交：`cf1bb8d`（本轮收口结构段末态；T2 证据段随后提交）
- 档位（profile）：delivery
- 标准版本：1.9（skill 内部 `references/integration-standards.md`）

## 摘要

- 套件数：15 个 shell 套件 + 9 个确定性检查 + 2 组 pytest + CLI 构建/测试 + shell 语法检查 + openspec validate
- 通过：15/15 shell 套件、9/9 确定性检查、2/2 pytest 组（84 + 26 = 110 用例）、CLI 74/74、`tsc` 构建 pass、`bash -n` 84 文件 0 失败
- 失败：`openspec validate --all --strict` 14 passed / **2 failed**（`spec/and-env-tidy`、`spec/andops-cli`，均为 requirement 文本 >500 字符的 WARNING 级 strict 判定，**既有红态、非本轮引入**）
- 覆盖率：未测量（本仓未接入覆盖率工具，不计失败）
- 结论：**通过（单元层功能面）/ 2 项 strict 警告既有红**；按 `integration-standards.md` §九 不阻断收口，驱动后续迭代收敛 requirement 文本长度

## 明细

| 用例 | 结果 | 备注 |
|------|------|------|
| `python -m pytest skills/_shared/tests -q` | pass | 84 passed / 0 failed（退出码 0） |
| `python -m pytest skills/and-article-validate/tests -q` | pass | 26 passed / 0 failed |
| `python skills/_shared/tests/check_norms.py .` | pass | errors 0 / warnings 0 |
| `check_base_definition.py` | pass | [4.5] 基础定义不变量：0 处违规 |
| `check_declaration_keys.py` | pass | [4.3] 声明面键校验：0 处缺失 |
| `check_no_action_verbs.py` | pass | [4.1] 共享契约动作动词：0 处命中 |
| `check_no_loose_defaults.py` | pass | [4.2] 默认常量散落：0 处命中（扫 34 文件） |
| `check_ns_normalization.py` | pass | [ns] 0 处不符（58 分支 × 2 前缀） |
| `check_skill_residue.py` | pass | 残留探测：0 处命中 |
| `check_skill_self_ref.py` | pass | 自引用探测：0 处命中 |
| `check_skill_copy_sync.py` | pass | [4.4] 副本同步：0 处不一致 |
| shell 套件（15 个 `skills/*/tests/*.test.sh`，机器域 env 由 `norms/agents-defaults.yaml` 的 `machine` 段注入） | pass | 15/15 套件 rc=0；`addressing` 31、`floor` 53、`machine-env-prefix` 43、`owner-coverage` 26、`version-defaults` 49、`invariants` 11、`storage-class` 10、`read-face-contract` 9、`observe-consistency` 6 等全 0 失败 |
| `cd cli && npm test`（`npm run build` + `node --test`） | pass | 74 tests / 74 pass / 0 fail（`tsc -p tsconfig.json` 构建通过） |
| `bash -n`（84 个 `.sh`） | pass | 84 文件 / 0 语法失败 |
| `openspec validate --all --strict` | **fail（2 项，既有）** | 14 passed / 2 failed：`spec/and-env-tidy`、`spec/andops-cli`；根因均为「Requirement text is very long (>500 characters)」WARNING 在 strict 下计为失败 |

## 失败根因

- `spec/andops-cli`、`spec/and-env-tidy` 的 strict 未过在基线 `7c023ec` 上同样存在（两组 spec 各有 4 项 / 1 项 requirement 文本超过 500 字符）；本轮归档新增 requirements 后文本长度进一步增长（`and update 幂等更新` 578 → 821 字符），但**不是本轮新引入的失败类型**。
- 处置建议（不在本轮内联修改，按 §九 出报告驱动新迭代）：把长 requirement 的示例与边界场景下沉到对应 `#### Scenario`，或拆分 requirement。

## 跨变更集成面

- 副本一致性：`.opencode/skills/**` 与 `skills/**` 双份经 `check_skill_copy_sync.py` 校 0 处不一致。
- 规则一致性：`check_norms.py` errors 0 / warnings 0；`check_skill_self_ref.py` / `check_skill_residue.py` 均 0 处命中。
- 协议一致性：`openspec validate --all --strict` 覆盖 3 个在飞 change + 13 个主 spec。

## 关键风险

- 环境层（系统内 / e2e）不适用（`env: "skip"`），跨变更的部署期集成问题不在本轮取证范围。
- `openspec validate --strict` 的 2 项红为文档质量类，建议后续迭代收敛，不掩盖为「全绿」。

**最后更新**：2026-10-18 ｜ **版本**：1.0
