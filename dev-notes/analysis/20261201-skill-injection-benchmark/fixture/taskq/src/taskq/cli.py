"""taskq 命令行入口。"""

import argparse
import json
import sys

from taskq import store


def _build_parser():
    parser = argparse.ArgumentParser(prog="taskq", description="最小任务管理 CLI")
    parser.add_argument("--db", default=store.DEFAULT_DB, help="JSON 存储路径")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="新增任务")
    add.add_argument("text", help="任务内容")

    listing = sub.add_parser("list", help="列出任务")
    listing.add_argument("--json", action="store_true", dest="as_json", help="以 JSON 输出")

    done = sub.add_parser("done", help="标记任务完成")
    done.add_argument("id", type=int)

    remove = sub.add_parser("remove", help="删除任务")
    remove.add_argument("id", type=int)
    return parser


def main(argv=None, db_path=None):
    """执行一次 CLI 调用；返回退出码。"""
    args = _build_parser().parse_args(argv)
    path = db_path or args.db
    try:
        data = store.load(path)
    except (OSError, ValueError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 1

    if args.command == "add":
        task = {"id": data["next_id"], "text": args.text, "done": False}
        data["next_id"] += 1
        data["tasks"].append(task)
        store.save(path, data)
        print(f"已添加 {task['id']}: {task['text']}")
        return 0

    if args.command == "list":
        tasks = data["tasks"]
        if args.as_json:
            print(json.dumps({"tasks": tasks}, ensure_ascii=False))
        elif not tasks:
            print("没有任务")
        else:
            print("ID\t完成\t内容")
            for task in tasks:
                state = "是" if task.get("done") else "否"
                print(f"{task['id']}\t{state}\t{task['text']}")
        return 0

    if args.command == "done":
        for task in data["tasks"]:
            if task.get("id") == args.id:
                task["done"] = True
                store.save(path, data)
                print(f"已完成 {args.id}")
                return 0
        print(f"错误: 任务 {args.id} 不存在", file=sys.stderr)
        return 1

    if args.command == "remove":
        for index, task in enumerate(data["tasks"]):
            if task.get("id") == args.id:
                del data["tasks"][index]
                store.save(path, data)
                print(f"已删除 {args.id}")
                return 0
        print(f"错误: 任务 {args.id} 不存在", file=sys.stderr)
        return 1

    return 2
