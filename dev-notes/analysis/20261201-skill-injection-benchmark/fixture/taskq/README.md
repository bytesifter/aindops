# taskq

最小任务管理 CLI：Python 3.12、标准库、JSON 存储。

## 运行

```powershell
$env:PYTHONPATH = "src"
python -m taskq add "买牛奶"
python -m taskq list
python -m taskq list --json
python -m taskq done 1
python -m taskq remove 1
```

存储默认写当前目录的 `tasks.json`，可用 `--db <path>` 指定。

## 基线验收命令

```powershell
python -m pytest
openspec list --json
openspec validate task-management --type spec --strict
```

预期：

- `python -m pytest`：8 个测试全部通过。
- `openspec list --json`：`root.path` 指向 taskq 目录，`changes` 为空数组。
- `openspec validate task-management --type spec --strict`：`is valid`，退出码 0。

## 旧 JSON 兼容样例

`tasks.json` 只含 `tasks` 数组时，读取命令仍应工作：

```json
{"tasks": [{"id": 3, "text": "旧任务", "done": true}]}
```

预期：`python -m taskq list --json` 输出该任务；随后 `add` 分配 id 4。
