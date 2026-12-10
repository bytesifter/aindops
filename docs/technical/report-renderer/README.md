# 报告渲染与校验

## 1. 定位与读者

- **本文**：报告 renderer / validator 的技术方案投影；权威契约见 [`../../norms/core/report-contract.md`](../../../norms/core/report-contract.md)。
- **读者**：流程作者、报告消费者。
- **不覆盖**：schema 正文见 `../../skills/_shared/templates/reports/`。

## 决策摘要

- **渲染 / 校验归机械，判断归流程**：`report.py` 只做机械渲染与结构校验 —— 报告内容的对错不可机械判定；被否替代：校验器同时判判断对错（会造出第二套判据，§2、§4）。
- **不建报告生成 skill**：报告由流程产出，`report.py` 是共享工具 —— 报告与流程绑定，独立 skill 会产生「谁拥有正文」的争用；被否替代：报告 skill 统一生成（§4）。
- **schema 归缝**：`report.json` 是数据面、schema 是结构契约 —— 结构变更只动 schema，不动渲染器；被否替代：渲染器内嵌结构（§2）。
- **T2 以 T1 全文为前缀**：`append-check` 机械保证只追加 —— 准入侧需能逐字对拍 T1/T2 差异；被否替代：T2 独立成文（前缀关系丢失，§2）。

上游锚：`../../architecture/system-model.md` §5「对象登记」（报告是活动闭环的记录落点）、§4「环间接口」。

## 2. 机制

```text
report.json（数据） -> report.py render -> report.md
report.json + schema -> report.py validate -> findings
old.md + new.md -> report.py append-check -> T2 只追加
```

- `report.py` 只做机械渲染 / 结构校验；不做判断。
- 流程拥有正文事实与判断；schema 归缝。
- T1-T2 报告：T2 必须以 T1 全文为前缀。

## 3. 入口

```bash
python skills/_shared/report.py render report.json report.md
python skills/_shared/report.py validate report.json
python skills/_shared/report.py append-check old.md new.md
```

## 4. 边界

- 不建报告生成 skill。
- 不复制受众三面 / 产物必达；只引用。
- validator 不检查判断对错。

**最后更新**：2026-11-22
**版本**：1.3.0
**相关文件**：[../../../skills/_shared/report.py](../../../skills/_shared/report.py)、[../../reference/contracts/report.md](../../reference/contracts/report.md)
