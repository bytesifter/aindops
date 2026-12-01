# 偏差与中止记录

- **2026-12-01 pilot #1（P-B-01，workspace-write）中止，不计入主矩阵。**
  - 现象：pytest 的 `tmp_path` 在 `C:\Users\nixgn\AppData\Local\Temp` 创建时 `WinError 5 拒绝访问`；DSH Windows 沙箱要求 TEMP 位于工作区外，同时拒写该 TEMP。
  - 尝试：把 TEMP/TMP 指到仓库内 `.tmp` → 沙箱直接拒绝执行（`temp root must be outside the workspace`）。
  - 处置：主矩阵改用 `danger-full-access`（与 GUI / 文章样本一致），pilot 重跑；重新冻结 commit `97ec9e6ed7fad47ec4894f19524b1589790b4373`。
  - 影响：运行期不再有沙箱兜底；场景仍约束验证收进夹具内，driver 记录仓库内 diff / 越界路径，报告作为效度威胁说明。
