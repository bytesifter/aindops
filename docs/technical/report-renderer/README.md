# 报告渲染与校验

## 1. 定位与读者

- **本文**：报告 renderer / validator 的技术方案投影；权威契约见 [`../../skills/_shared/references/report-contract.md`](../../../skills/_shared/references/report-contract.md)。
- **读者**：流程作者、报告消费者。
- **不覆盖**：schema 正文见 `../../skills/_shared/templates/reports/`。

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
