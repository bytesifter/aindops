# 系统内测试报告 — relocate-machine-boundary-authority

- 层级：系统内（integration）
- 执行位置：目标环境
- 结果：未执行
- 原因：`.opencode/andops.yaml` 声明 `env: skip`（无环境层）+ 无 `deploy/deploy.sh` 标准入口 → 环境层不适用

## 结果
- 用例数：0；通过：0；失败：0；覆盖率：不适用
- overall：未执行

## 关键风险
- 环境层不适用（已声明 skip），无环境内测试对象。