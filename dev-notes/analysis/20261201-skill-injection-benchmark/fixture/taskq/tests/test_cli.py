import json

from taskq import cli, store


def test_add_and_list_json(tmp_path, capsys):
    db = tmp_path / "tasks.json"
    assert cli.main(["add", "买牛奶"], db_path=db) == 0
    capsys.readouterr()  # 清空 add 的输出
    assert cli.main(["list", "--json"], db_path=db) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["tasks"] == [{"id": 1, "text": "买牛奶", "done": False}]
    assert store.load(db)["next_id"] == 2


def test_list_empty(tmp_path, capsys):
    db = tmp_path / "tasks.json"
    assert cli.main(["list"], db_path=db) == 0
    assert capsys.readouterr().out.strip() == "没有任务"


def test_list_table(tmp_path, capsys):
    db = tmp_path / "tasks.json"
    cli.main(["add", "写周报"], db_path=db)
    cli.main(["done", "1"], db_path=db)
    assert cli.main(["list"], db_path=db) == 0
    out = capsys.readouterr().out
    assert "ID\t完成\t内容" in out
    assert "1\t是\t写周报" in out


def test_done_and_remove(tmp_path, capsys):
    db = tmp_path / "tasks.json"
    cli.main(["add", "跑步"], db_path=db)
    assert cli.main(["done", "1"], db_path=db) == 0
    assert store.load(db)["tasks"][0]["done"] is True
    assert cli.main(["remove", "1"], db_path=db) == 0
    assert store.load(db)["tasks"] == []


def test_missing_id_returns_nonzero(tmp_path, capsys):
    db = tmp_path / "tasks.json"
    assert cli.main(["done", "9"], db_path=db) == 1
    assert cli.main(["remove", "9"], db_path=db) == 1
    assert "不存在" in capsys.readouterr().err


def test_legacy_store_without_metadata(tmp_path, capsys):
    db = tmp_path / "tasks.json"
    db.write_text(
        json.dumps({"tasks": [{"id": 3, "text": "旧任务", "done": True}]}, ensure_ascii=False),
        encoding="utf-8",
    )
    assert cli.main(["list", "--json"], db_path=db) == 0
    legacy = json.loads(capsys.readouterr().out)
    assert legacy["tasks"][0]["id"] == 3
    assert cli.main(["add", "新任务"], db_path=db) == 0
    assert store.load(db)["next_id"] == 5
    assert store.load(db)["tasks"][-1]["id"] == 4


def test_invalid_store_reports_error(tmp_path, capsys):
    db = tmp_path / "tasks.json"
    db.write_text("[]", encoding="utf-8")
    assert cli.main(["list"], db_path=db) == 1
    assert "存储格式无效" in capsys.readouterr().err


def test_save_creates_parent_directory(tmp_path):
    db = tmp_path / "nested" / "tasks.json"
    store.save(db, {"version": 1, "next_id": 1, "tasks": []})
    assert db.exists()
    assert store.load(db)["tasks"] == []
