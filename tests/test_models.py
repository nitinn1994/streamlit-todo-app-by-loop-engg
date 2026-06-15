from datetime import datetime
from models import Task, Priority


def test_task_creation_with_defaults():
    task = Task(title="Buy milk")
    assert task.title == "Buy milk"
    assert task.description == ""
    assert task.completed is False
    assert task.priority == Priority.MEDIUM
    assert isinstance(task.created_at, datetime)
    assert task.id is None


def test_task_creation_with_all_fields():
    now = datetime(2026, 1, 1, 12, 0, 0)
    task = Task(
        id=1,
        title="Read book",
        description="Finish chapter 3",
        completed=True,
        priority=Priority.HIGH,
        created_at=now,
    )
    assert task.id == 1
    assert task.title == "Read book"
    assert task.description == "Finish chapter 3"
    assert task.completed is True
    assert task.priority == Priority.HIGH
    assert task.created_at == now


def test_priority_values():
    assert Priority.LOW.value == "low"
    assert Priority.MEDIUM.value == "medium"
    assert Priority.HIGH.value == "high"


def test_task_to_dict():
    task = Task(id=1, title="Test", priority=Priority.LOW)
    d = task.to_dict()
    assert d["id"] == 1
    assert d["title"] == "Test"
    assert d["priority"] == "low"
    assert d["completed"] == 0
    assert "created_at" in d


def test_task_from_row():
    row = (1, "Test task", "desc", 0, "high", "2026-01-01 12:00:00")
    task = Task.from_row(row)
    assert task.id == 1
    assert task.title == "Test task"
    assert task.description == "desc"
    assert task.completed is False
    assert task.priority == Priority.HIGH
    assert task.created_at == datetime(2026, 1, 1, 12, 0, 0)


def test_task_from_row_with_none_description():
    row = (2, "Task with null desc", None, 0, "medium", "2026-01-01 12:00:00")
    task = Task.from_row(row)
    assert task.description == ""


def test_task_from_row_with_completed_true():
    row = (3, "Done task", "Some desc", 1, "low", "2026-01-01 12:00:00")
    task = Task.from_row(row)
    assert task.completed is True


def test_task_round_trip():
    original = Task(id=5, title="Round trip", description="Test desc", priority=Priority.HIGH)
    d = original.to_dict()
    row = (d["id"], d["title"], d["description"], d["completed"], d["priority"], d["created_at"])
    reconstructed = Task.from_row(row)
    assert reconstructed.id == original.id
    assert reconstructed.title == original.title
    assert reconstructed.description == original.description
    assert reconstructed.completed == original.completed
    assert reconstructed.priority == original.priority


def test_task_empty_title_raises():
    import pytest as pt
    with pt.raises(ValueError, match="cannot be empty"):
        Task(title="")


def test_task_title_too_long_raises():
    import pytest as pt
    with pt.raises(ValueError, match="200 characters"):
        Task(title="x" * 201)


def test_task_description_too_long_raises():
    import pytest as pt
    with pt.raises(ValueError, match="2000 characters"):
        Task(title="Valid title", description="x" * 2001)
