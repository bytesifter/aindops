# 偏差与中止记录

- **2026-12-01 pilot #1（P-B-01，workspace-write）中止，不计入主矩阵。**
  - 现象：pytest 的 `tmp_path` 在 `C:\Users\nixgn\AppData\Local\Temp` 创建时 `WinError 5 拒绝访问`；DSH Windows 沙箱要求 TEMP 位于工作区外，同时拒写该 TEMP。
  - 尝试：把 TEMP/TMP 指到仓库内 `.tmp` → 沙箱直接拒绝执行（`temp root must be outside the workspace`）。
  - 处置：主矩阵改用 `danger-full-access`（与 GUI / 文章样本一致），pilot 重跑；重新冻结 commit `97ec9e6ed7fad47ec4894f19524b1589790b4373`。
  - 影响：运行期不再有沙箱兜底；场景仍约束验证收进夹具内，driver 记录仓库内 diff / 越界路径，报告作为效度威胁说明。

- **2026-12-02 主矩阵首次运行作废（不计入分析）。**
  - 现象：夜间机器休眠导致 A-01 第 8 轮请求挂起约 9.5 小时后超时；恢复后 provider 出现一段 TIMEOUT 窗口，A-02/B-01/B-02/A-03 全部轮次 
c=1、零 token。
  - 处置：无效 run 移入 BENCH_ROOT/invalid-20261202/；主 manifest 重置；driver 增加“单轮硬失败立即中止”判定；
un_matrix.py 增加 Windows keep-awake 防止休眠；重新跑主矩阵。
  - 影响：无效 attempt 的 session / meta 保留为证据，报告在偏差一节列明。
