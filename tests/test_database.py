import pytest
from database import TodoDatabase
from models import Task, Priority


@pytest.fixture
def db():
    database = TodoDatabase(":memory:")
    yield database
    database.close()


def test_add_task(db):
    task = Task(title="Buy groceries", description="Milk and eggs", priority=Priority.HIGH)
    task_id = db.add_task(task)
    assert task_id == 1


def test_get_all_tasks_empty(db):
    tasks = db.get_all_tasks()
    assert tasks == []


def test_get_all_tasks_after_add(db):
    db.add_task(Task(title="Task 1"))
    db.add_task(Task(title="Task 2"))
    tasks = db.get_all_tasks()
    assert len(tasks) == 2
    assert {t.title for t in tasks} == {"Task 1", "Task 2"}


def test_get_task_by_id(db):
    task_id = db.add_task(Task(title="Find me"))
    task = db.get_task_by_id(task_id)
    assert task is not None
    assert task.title == "Find me"
    assert task.id == task_id


def test_get_task_by_id_not_found(db):
    task = db.get_task_by_id(999)
    assert task is None


def test_update_task(db):
    task_id = db.add_task(Task(title="Old title"))
    db.update_task(task_id, title="New title", description="Updated", priority=Priority.LOW)
    updated = db.get_task_by_id(task_id)
    assert updated.title == "New title"
    assert updated.description == "Updated"
    assert updated.priority == Priority.LOW


def test_delete_task(db):
    task_id = db.add_task(Task(title="Delete me"))
    db.delete_task(task_id)
    task = db.get_task_by_id(task_id)
    assert task is None


def test_complete_task(db):
    task_id = db.add_task(Task(title="Complete me"))
    task_before = db.get_task_by_id(task_id)
    assert task_before.completed is False
    db.complete_task(task_id)
    task_after = db.get_task_by_id(task_id)
    assert task_after.completed is True


def test_uncomplete_task(db):
    task_id = db.add_task(Task(title="Toggle", completed=True))
    db.uncomplete_task(task_id)
    task = db.get_task_by_id(task_id)
    assert task.completed is False


def test_search_tasks(db):
    db.add_task(Task(title="Buy groceries"))
    db.add_task(Task(title="Write code"))
    db.add_task(Task(title="Buy books", description="Technical books"))
    results = db.search_tasks("buy")
    assert len(results) == 2
    titles = [t.title for t in results]
    assert "Buy groceries" in titles
    assert "Buy books" in titles


def test_search_tasks_in_description(db):
    db.add_task(Task(title="Study", description="Read the python book"))
    results = db.search_tasks("python")
    assert len(results) == 1
    assert results[0].title == "Study"


def test_search_tasks_case_insensitive(db):
    db.add_task(Task(title="UPPERCASE TASK"))
    results = db.search_tasks("uppercase")
    assert len(results) == 1


def test_filter_by_completed(db):
    db.add_task(Task(title="Done task", completed=True))
    db.add_task(Task(title="Pending task", completed=False))
    completed = db.filter_tasks(completed=True)
    pending = db.filter_tasks(completed=False)
    assert len(completed) == 1
    assert completed[0].title == "Done task"
    assert len(pending) == 1
    assert pending[0].title == "Pending task"


def test_filter_by_priority(db):
    db.add_task(Task(title="High prio", priority=Priority.HIGH))
    db.add_task(Task(title="Low prio", priority=Priority.LOW))
    db.add_task(Task(title="Med prio", priority=Priority.MEDIUM))
    high = db.filter_tasks(priority=Priority.HIGH)
    assert len(high) == 1
    assert high[0].title == "High prio"


def test_filter_by_priority_and_completed(db):
    db.add_task(Task(title="High done", priority=Priority.HIGH, completed=True))
    db.add_task(Task(title="High pending", priority=Priority.HIGH, completed=False))
    result = db.filter_tasks(priority=Priority.HIGH, completed=True)
    assert len(result) == 1
    assert result[0].title == "High done"


def test_search_tasks_percent_wildcard_literal(db):
    db.add_task(Task(title="50% done"))
    db.add_task(Task(title="Completely done"))
    results = db.search_tasks("50%")
    assert len(results) == 1
    assert results[0].title == "50% done"


def test_search_tasks_underscore_literal(db):
    db.add_task(Task(title="task_one"))
    db.add_task(Task(title="task two"))
    results = db.search_tasks("task_one")
    assert len(results) == 1
    assert results[0].title == "task_one"


def test_get_statistics(db):
    db.add_task(Task(title="T1", completed=True, priority=Priority.HIGH))
    db.add_task(Task(title="T2", completed=False, priority=Priority.HIGH))
    db.add_task(Task(title="T3", completed=False, priority=Priority.LOW))
    stats = db.get_statistics()
    assert stats["total"] == 3
    assert stats["completed"] == 1
    assert stats["pending"] == 2
    assert stats["by_priority"]["high"] == 2
    assert stats["by_priority"]["low"] == 1
