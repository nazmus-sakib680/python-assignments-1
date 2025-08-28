from datetime import datetime
import json
from pathlib import Path
from typing import Optional


def _read_tasks(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, mode="r", encoding="utf-8", newline="") as fl:
        try:
            return json.load(fl)
        except:
            return []


def _write_tasks(path: Path, tasks: list[dict]) -> None:
    with open(path, "w") as fl:
        json.dump(tasks, fl, indent=4)


def _get_next_id(tasks: list[dict]) -> int:
    return max([task["id"] for task in tasks], default=0) + 1


def add_task(
    path: Path, title: str, tags: Optional[list[str]] = None, due: Optional[str] = None
) -> dict:
    tasks = _read_tasks(path)
    new_task = {
        "id": _get_next_id(tasks),
        "title": title,
        "done": False,
        "tags": tags or [],
        "due": due,
        "created_at": datetime.now().isoformat(),
    }

    tasks.append(new_task)
    _write_tasks(path, tasks)
    return new_task


def list_tasks(
    path: Path,
    status: Optional[str] = None,
    tags: Optional[list[str]] = None,
    due_before: Optional[str] = None,
    title: Optional[str] = None,
    sort_by: str = "created",
) -> list[dict]:
    tasks = _read_tasks(path)
    if status == "open":
        tasks = [t for t in tasks if not t["done"]]
    elif status == "done":
        tasks = [t for t in tasks if t["done"]]

    if tags:
        tasks = [t for t in tasks if all(tag in t["tags"] for tag in tags)]

    if due_before:
        tasks = [t for t in tasks if t["due"] and t["due"] <= due_before]

    if title:
        tasks = [t for t in tasks if title.lower() in t["title"].lower()]

    def sort_key(task):
        primary_key = task.get(sort_by)
        if sort_by == "due" and primary_key is None:
            primary_key = "9999-99-99"
        return (primary_key, task["id"])

    tasks.sort(key=sort_key)
    return tasks


def _find_task(tasks: list[dict], task_id: int) -> Optional[dict]:
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


def complete_task(path: Path, task_id: int) -> bool:
    tasks = _read_tasks(path)
    task = _find_task(tasks, task_id)
    if task:
        task["done"] = True
        _write_tasks(path, tasks)
        return True
    return False


def update_task(path: Path, task_id: int, **fields) -> bool:
    tasks = _read_tasks(path)
    task = _find_task(tasks, task_id)
    if task:
        for key, value in fields.items():
            if value is not None:
                task[key] = value
        _write_tasks(path, tasks)
        return True
    return False


def delete_task(path: Path, task_id: int) -> bool:
    tasks = _read_tasks(path)
    task = _find_task(tasks, task_id)
    if task:
        tasks.remove(task)
        _write_tasks(path, tasks)
        return True
    return False
