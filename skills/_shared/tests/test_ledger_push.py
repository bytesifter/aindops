"""台账写链推送单测（change wire-ledger-push-after-append）：pushed / deferred / skipped 三档。

fixture 用本地 bare 仓做 origin（真实 git 语义，[禁止] 桩化 subprocess —— 非 fast-forward
与「不可达」两类失败只能由 git 原生复现）。
"""

import inspect
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "_shared" / "scripts" / "ledger"))

import ledger  # noqa: E402

LEDGER_SCRIPT = ROOT / "skills" / "_shared" / "scripts" / "ledger" / "ledger.py"

EVENT = {
    "ts": "2026-11-29T17:00:00+08:00",
    "actor": "ledger-test",
    "type": "register",
    "ledger": "F",
    "id": "F-01",
    "stage": "pre-dispatch",
    "payload": {
        "编号": "F-01",
        "领域": "skill",
        "问题": "测试事件",
        "证据（短指针）": "测试",
        "影响": "测试",
        "评分": "10 [1,1,1,1,1]",
        "优先级": "P2",
        "状态": "待修",
        "去向": "测试",
        "change": "push-test",
    },
}


def _git(args, cwd=None):
    proc = subprocess.run(
        ["git", *args], cwd=str(cwd) if cwd else None,
        capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode == 0, proc.stderr
    return proc.stdout


def _seed_repo(tmp_path, *, with_remote=True):
    """工作仓 + 本地 bare origin（已设 upstream）；`with_remote=False` 造无 upstream 现场。"""
    repo = tmp_path / "work"
    repo.mkdir()
    _git(["init", "-q", "--initial-branch=master", str(repo)])
    _git(["-C", str(repo), "config", "user.name", "ledger-test"])
    _git(["-C", str(repo), "config", "user.email", "ledger@test.local"])
    (repo / "dev-notes").mkdir()
    (repo / "dev-notes" / "issues.md").write_text("# 问题台账\n\n## 开放问题\n\n", encoding="utf-8")
    _git(["-C", str(repo), "add", "-A"])
    _git(["-C", str(repo), "commit", "-q", "-m", "init"])
    if not with_remote:
        return repo, None
    bare = tmp_path / "origin.git"
    _git(["init", "-q", "--bare", "--initial-branch=master", str(bare)])
    _git(["-C", str(repo), "remote", "add", "origin", str(bare)])
    _git(["-C", str(repo), "push", "-q", "-u", "origin", "master"])
    return repo, bare


def _write_event_file(tmp_path):
    path = tmp_path / "event.json"
    path.write_text(json.dumps(EVENT, ensure_ascii=False), encoding="utf-8")
    return path


def _cli_append(repo, event_file, *extra, env=None):
    return subprocess.run(
        [sys.executable, str(LEDGER_SCRIPT), "append", "--event", str(event_file),
         "--root", str(repo), *extra],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )


def test_push_after_commit_pushes_to_origin(tmp_path):
    repo, bare = _seed_repo(tmp_path)
    appended = ledger.append_event(repo, dict(EVENT))
    assert appended["ok"] is True, appended["findings"]
    commit = ledger.commit_event(repo, EVENT, appended)
    assert commit["ok"] is True, commit["findings"]
    push = commit["push"]
    assert push["status"] == "pushed" and push["ok"] is True
    assert push["attempted"] is True
    assert push["ahead_before"] == 1 and push["pushed_commits"] == 1
    assert _git(["-C", str(bare), "rev-parse", "master"]).strip() == _git(
        ["-C", str(repo), "rev-parse", "HEAD"]
    ).strip()


def test_non_fast_forward_is_deferred_and_keeps_commit(tmp_path):
    repo, bare = _seed_repo(tmp_path)
    other = tmp_path / "other"
    _git(["clone", "-q", str(bare), str(other)])
    _git(["-C", str(other), "config", "user.name", "other"])
    _git(["-C", str(other), "config", "user.email", "other@test.local"])
    _git(["-C", str(other), "commit", "-q", "--allow-empty", "-m", "advance"])
    _git(["-C", str(other), "push", "-q", "origin", "master"])

    appended = ledger.append_event(repo, dict(EVENT))
    assert appended["ok"] is True, appended["findings"]
    commit = ledger.commit_event(repo, EVENT, appended)
    assert commit["ok"] is True, commit["findings"]
    push = commit["push"]
    assert push["status"] == "deferred" and push["ok"] is False
    assert push["attempted"] is True and push["reason"]
    # 可见性失败不回退：事件行 + 本地提交都在
    assert "docs(ledger):" in _git(["-C", str(repo), "log", "-1", "--pretty=%s"])
    event_file = repo / "dev-notes" / "ledger" / "events" / "events-2026-11.jsonl"
    assert '"F-01"' in event_file.read_text(encoding="utf-8")
    # [禁止] --force：实现体（代码，非 docstring）无该参数
    assert '"--force"' not in inspect.getsource(ledger._push_ledger)


def test_unreachable_origin_is_deferred(tmp_path):
    repo, _ = _seed_repo(tmp_path)
    _git(["-C", str(repo), "remote", "set-url", "origin", str(tmp_path / "missing.git")])
    appended = ledger.append_event(repo, dict(EVENT))
    commit = ledger.commit_event(repo, EVENT, appended)
    assert commit["ok"] is True, commit["findings"]
    push = commit["push"]
    assert push["status"] == "deferred" and push["ok"] is False
    assert push["reason"]
    assert "docs(ledger):" in _git(["-C", str(repo), "log", "-1", "--pretty=%s"])


def test_no_upstream_is_skipped(tmp_path):
    repo, _ = _seed_repo(tmp_path, with_remote=False)
    appended = ledger.append_event(repo, dict(EVENT))
    commit = ledger.commit_event(repo, EVENT, appended)
    assert commit["ok"] is True, commit["findings"]
    push = commit["push"]
    assert push["status"] == "skipped_no_upstream"
    assert push["attempted"] is False and push["reason"]


def test_cli_no_push_switch_and_env(tmp_path):
    repo, _ = _seed_repo(tmp_path)
    event_file = _write_event_file(tmp_path)
    proc = _cli_append(repo, event_file, "--no-push")
    assert proc.returncode == 0, proc.stderr
    payload = json.loads(proc.stdout)
    assert payload["push"]["status"] == "skipped_by_request"

    env = os.environ.copy()
    env["AINDOPS_LEDGER_NO_PUSH"] = "1"
    event = {**EVENT, "id": "F-02", "ts": "2026-11-29T17:01:00+08:00",
             "payload": {**EVENT["payload"], "编号": "F-02"}}
    event_path = tmp_path / "event2.json"
    event_path.write_text(json.dumps(event, ensure_ascii=False), encoding="utf-8")
    proc2 = _cli_append(repo, event_path, env=env)
    assert proc2.returncode == 0, proc2.stderr
    assert json.loads(proc2.stdout)["push"]["status"] == "skipped_by_request"


def test_cli_no_commit_has_no_push_section(tmp_path):
    repo, _ = _seed_repo(tmp_path)
    event_file = _write_event_file(tmp_path)
    before = _git(["-C", str(repo), "rev-list", "--count", "HEAD"]).strip()
    proc = _cli_append(repo, event_file, "--no-commit")
    assert proc.returncode == 0, proc.stderr
    payload = json.loads(proc.stdout)
    assert "push" not in payload and "commit" not in payload
    assert _git(["-C", str(repo), "rev-list", "--count", "HEAD"]).strip() == before


def test_cli_two_appends_push_each_and_recover_after_divergence(tmp_path):
    """真链复算：连续两笔都 pushed；他方推进后 deferred，人工 rebase 后再推成功（design D4）。"""
    repo, bare = _seed_repo(tmp_path)
    first = _cli_append(repo, _write_event_file(tmp_path))
    assert first.returncode == 0, first.stderr
    assert json.loads(first.stdout)["push"]["status"] == "pushed"

    second_event = {**EVENT, "id": "F-02", "ts": "2026-11-29T17:05:00+08:00",
                    "payload": {**EVENT["payload"], "编号": "F-02"}}
    second_path = tmp_path / "event-b.json"
    second_path.write_text(json.dumps(second_event, ensure_ascii=False), encoding="utf-8")
    second = _cli_append(repo, second_path)
    assert second.returncode == 0, second.stderr
    assert json.loads(second.stdout)["push"]["status"] == "pushed"
    assert _git(["-C", str(bare), "rev-parse", "master"]).strip() == _git(
        ["-C", str(repo), "rev-parse", "HEAD"]
    ).strip()

    third_event = {**EVENT, "id": "F-03", "ts": "2026-11-29T17:10:00+08:00",
                   "payload": {**EVENT["payload"], "编号": "F-03"}}
    third_path = tmp_path / "event-c.json"
    third_path.write_text(json.dumps(third_event, ensure_ascii=False), encoding="utf-8")
    other = tmp_path / "other"
    _git(["clone", "-q", str(bare), str(other)])
    _git(["-C", str(other), "config", "user.name", "other"])
    _git(["-C", str(other), "config", "user.email", "other@test.local"])
    _git(["-C", str(other), "commit", "-q", "--allow-empty", "-m", "advance"])
    _git(["-C", str(other), "push", "-q", "origin", "master"])
    third = _cli_append(repo, third_path)
    assert third.returncode == 0, third.stderr
    assert json.loads(third.stdout)["push"]["status"] == "deferred"

    _git(["-C", str(repo), "pull", "-q", "--rebase", "origin", "master"])
    fourth_event = {**EVENT, "id": "F-04", "ts": "2026-11-29T17:15:00+08:00",
                    "payload": {**EVENT["payload"], "编号": "F-04"}}
    fourth_path = tmp_path / "event-d.json"
    fourth_path.write_text(json.dumps(fourth_event, ensure_ascii=False), encoding="utf-8")
    fourth = _cli_append(repo, fourth_path)
    assert fourth.returncode == 0, fourth.stderr
    assert json.loads(fourth.stdout)["push"]["status"] == "pushed"
