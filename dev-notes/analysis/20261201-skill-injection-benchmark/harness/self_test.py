#!/usr/bin/env python3
"""harness 自检：2 轮 headless 冒烟，验证 session id、注入计数、续接不重注。"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import driver  # noqa: E402

EXPLORE_PROMPT = "/openspec-explore 只回答一句话：你当前处于什么模式？不要读文件、不要运行命令。"
FOLLOWUP_PROMPT = "只回答 ok 两个字符，不要读文件、不要运行命令。"


def main(argv=None):
    parser = argparse.ArgumentParser(description="harness 自检")
    parser.add_argument("--bench-root", default=str(driver.DEFAULT_BENCH_ROOT))
    parser.add_argument("--patch")
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args(argv)

    bench_root = Path(args.bench_root)
    patch = Path(args.patch) if args.patch else bench_root / "headless.patch.local.yml"
    if not patch.is_file():
        raise SystemExit(f"缺少 headless patch：{patch}")
    work = Path(tempfile.mkdtemp(prefix="dsh-bench-self-test-"))
    repo = work / "repo"
    try:
        repo.mkdir(parents=True)
        target = repo / ".dsh" / "skills" / "openspec-explore"
        target.mkdir(parents=True)
        shutil.copytree(driver.REPO_ROOT / ".dsh" / "skills" / "openspec-explore", target, dirs_exist_ok=True)
        subprocess.run(
            [driver.OPENSPEC_BIN, "init", "--tools", "none", "--language", "中文", "--no-animation", "."],
            cwd=str(repo),
            capture_output=True,
            text=True,
        )

        rc1, out1, err1, _, _ = driver.run_headless(EXPLORE_PROMPT, repo, patch, None, args.timeout)
        session_id, _, _, _ = driver.parse_events(out1)
        assert rc1 == 0, f"第一轮失败 rc={rc1}: {err1[-500:]}"
        assert session_id, "未捕获 session id"

        rc2, out2, err2, _, _ = driver.run_headless(FOLLOWUP_PROMPT, repo, patch, session_id, args.timeout)
        assert rc2 == 0, f"第二轮失败 rc={rc2}: {err2[-500:]}"

        log = driver.find_session_log(session_id)
        assert log is not None, "未找到 session 日志"
        rows = driver.session_rows(log)
        counts = driver.injection_counts(rows)
        turn_starts = sum(1 for row in rows if row.get("type") == "turn/start")
        assert counts.get("openspec-explore") == 1, f"注入计数应为 1，实际 {counts}"
        assert turn_starts == 2, f"turn/start 应为 2，实际 {turn_starts}"
        assert "ok" in out2.lower(), f"第二轮回答异常: {out2[:200]}"
        print(
            json.dumps(
                {
                    "self_test": "PASS",
                    "session_id": session_id,
                    "turn_starts": turn_starts,
                    "injection_counts": counts,
                    "session_log": str(log),
                },
                ensure_ascii=False,
            )
        )
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
