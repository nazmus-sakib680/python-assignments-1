import pytest

from assignments.todo import todo_calc as todo


@pytest.fixture
def tasks_file(tmp_path):
    return tmp_path / "test_tasks.json"


@pytest.fixture
def sample_tasks(tasks_file):
    """A fixture that pre-populates the test file with sample data."""
    tasks = [
        {
            "id": 1,
            "title": "Write tests",
            "done": False,
            "tags": ["dev", "qa"],
            "due": "2025-09-05",
            "created_at": "2025-08-28T10:00:00",
        },
        {
            "id": 2,
            "title": "Refactor core",
            "done": False,
            "tags": ["backend"],
            "due": "2025-09-10",
            "created_at": "2025-08-27T11:00:00",
        },
        {
            "id": 3,
            "title": "Deploy to staging",
            "done": True,
            "tags": ["ops"],
            "due": None,
            "created_at": "2025-08-26T12:00:00",
        },
    ]
    todo._write_tasks(tasks_file, tasks)
    return tasks_file


def test_add_task(tasks_file):
    """Tests adding a new task to an empty file."""
    task = todo.add_task(tasks_file, "First task", tags=["initial"], due="2025-10-01")
    assert task["id"] == 1
    assert task["title"] == "First task"
    assert task["tags"] == ["initial"]

    tasks = todo._read_tasks(tasks_file)
    assert len(tasks) == 1
    assert tasks[0]["title"] == "First task"


def test_list_tasks_no_filters(sample_tasks):
    """Tests listing all tasks without any filters."""
    tasks = todo.list_tasks(sample_tasks)
    assert len(tasks) == 3


def test_list_tasks_filter_by_status(sample_tasks):
    """Tests filtering tasks by 'open' and 'done' status."""
    open_tasks = todo.list_tasks(sample_tasks, status="open")
    done_tasks = todo.list_tasks(sample_tasks, status="done")
    assert len(open_tasks) == 2
    assert len(done_tasks) == 1
    assert done_tasks[0]["title"] == "Deploy to staging"


def test_list_tasks_filter_by_tags(sample_tasks):
    """Tests filtering tasks by one or more tags."""
    dev_tasks = todo.list_tasks(sample_tasks, tags=["dev"])
    qa_dev_tasks = todo.list_tasks(sample_tasks, tags=["qa", "dev"])
    assert len(dev_tasks) == 1
    assert len(qa_dev_tasks) == 1
    assert todo.list_tasks(sample_tasks, tags=["nonexistent"]) == []


def test_list_tasks_filter_by_title(sample_tasks):
    """Tests case-insensitive filtering by title."""
    refactor_tasks = todo.list_tasks(sample_tasks, title="refactor")
    assert len(refactor_tasks) == 1
    assert refactor_tasks[0]["id"] == 2


def test_list_tasks_sort_by_due_date(sample_tasks):
    """Tests sorting by due date, ensuring stable sort."""
    tasks = todo.list_tasks(sample_tasks, sort_by="due")
    assert [t["id"] for t in tasks] == [1, 2, 3]


def test_complete_task(sample_tasks):
    """Tests marking a task as complete."""
    assert todo.complete_task(sample_tasks, 1) is True
    task = todo._find_task(todo._read_tasks(sample_tasks), 1)
    assert task["done"] is True
    assert todo.complete_task(sample_tasks, 99) is False


def test_update_task(sample_tasks):
    """Tests updating a task's title, tags, and due date."""
    updates = {"title": "Write better tests", "tags": ["testing"], "due": "2025-09-06"}
    assert todo.update_task(sample_tasks, 1, **updates) is True
    task = todo._find_task(todo._read_tasks(sample_tasks), 1)
    assert task["title"] == "Write better tests"
    assert task["tags"] == ["testing"]
    assert task["due"] == "2025-09-06"
    assert todo.update_task(sample_tasks, 99, title="New") is False


def test_delete_task(sample_tasks):
    """Tests deleting a task."""
    assert todo.delete_task(sample_tasks, 2) is True
    tasks = todo._read_tasks(sample_tasks)
    assert len(tasks) == 2
    assert todo._find_task(tasks, 2) is None
    assert todo.delete_task(sample_tasks, 99) is False
