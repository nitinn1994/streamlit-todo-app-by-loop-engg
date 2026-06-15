import pytest
from models import Task, Priority
from database import TodoDatabase


@pytest.fixture
def db():
    database = TodoDatabase(":memory:")
    yield database
    database.close()


# --- app.py pure function tests ---

def test_priority_badge_high():
    from app import priority_badge
    assert priority_badge(Priority.HIGH) == "🔴"


def test_priority_badge_medium():
    from app import priority_badge
    assert priority_badge(Priority.MEDIUM) == "🟡"


def test_priority_badge_low():
    from app import priority_badge
    assert priority_badge(Priority.LOW) == "🟢"


def test_get_filtered_tasks_search(db):
    from app import get_filtered_tasks
    db.add_task(Task(title="Python tutorial"))
    db.add_task(Task(title="Buy coffee"))
    results = get_filtered_tasks(db, "python", "All", "All")
    assert len(results) == 1
    assert results[0].title == "Python tutorial"


def test_get_filtered_tasks_no_search_all(db):
    from app import get_filtered_tasks
    db.add_task(Task(title="T1", completed=True))
    db.add_task(Task(title="T2", completed=False))
    results = get_filtered_tasks(db, "", "All", "All")
    assert len(results) == 2


def test_get_filtered_tasks_filter_pending(db):
    from app import get_filtered_tasks
    db.add_task(Task(title="Done", completed=True))
    db.add_task(Task(title="Pending"))
    results = get_filtered_tasks(db, "", "Pending", "All")
    assert len(results) == 1
    assert results[0].title == "Pending"


def test_get_filtered_tasks_filter_completed(db):
    from app import get_filtered_tasks
    db.add_task(Task(title="Done", completed=True))
    db.add_task(Task(title="Pending"))
    results = get_filtered_tasks(db, "", "Completed", "All")
    assert len(results) == 1
    assert results[0].title == "Done"


def test_get_filtered_tasks_filter_by_priority(db):
    from app import get_filtered_tasks
    db.add_task(Task(title="High prio", priority=Priority.HIGH))
    db.add_task(Task(title="Low prio", priority=Priority.LOW))
    results = get_filtered_tasks(db, "", "All", "High")
    assert len(results) == 1
    assert results[0].title == "High prio"


# --- database integration tests ---

def test_statistics_empty_db(db):
    stats = db.get_statistics()
    assert stats["total"] == 0
    assert stats["completed"] == 0
    assert stats["pending"] == 0


def test_statistics_with_tasks(db):
    db.add_task(Task(title="T1", priority=Priority.HIGH))
    db.add_task(Task(title="T2", priority=Priority.HIGH, completed=True))
    db.add_task(Task(title="T3", priority=Priority.MEDIUM))
    stats = db.get_statistics()
    assert stats["total"] == 3
    assert stats["completed"] == 1
    assert stats["pending"] == 2
    assert stats["by_priority"].get("high") == 2
    assert stats["by_priority"].get("medium") == 1


# --- Streamlit UI function tests (mocked st) ---
import sys
from unittest.mock import MagicMock, patch, PropertyMock


def _make_col():
    """Create a mock column context manager."""
    col = MagicMock()
    col.__enter__ = MagicMock(return_value=None)
    col.__exit__ = MagicMock(return_value=False)
    return col


class _SessionState(dict):
    """Mimics Streamlit's SessionState: supports both dict-style and attribute-style access."""

    def __getattr__(self, key):
        try:
            return self[key]
        except KeyError:
            raise AttributeError(key)

    def __setattr__(self, key, value):
        self[key] = value

    def __delattr__(self, key):
        try:
            del self[key]
        except KeyError:
            raise AttributeError(key)


@pytest.fixture
def mock_st(monkeypatch):
    """Patch app.st with a MagicMock that supports context managers."""
    mock = MagicMock()
    # session_state behaves like Streamlit's SessionState (dict + attribute access)
    mock.session_state = _SessionState()
    # forms are context managers
    mock.form.return_value.__enter__ = MagicMock(return_value=None)
    mock.form.return_value.__exit__ = MagicMock(return_value=False)
    # sidebar is a context manager
    mock.sidebar.__enter__ = MagicMock(return_value=None)
    mock.sidebar.__exit__ = MagicMock(return_value=False)
    # columns returns 2 or 5 mock col objects depending on call
    cols2 = (_make_col(), _make_col())
    cols5 = (_make_col(), _make_col(), _make_col(), _make_col(), _make_col())

    def _columns(sizes):
        # sizes can be an int (e.g. 2) or a list (e.g. [0.5, 4, 1.5, 1, 1])
        n = sizes if isinstance(sizes, int) else len(sizes)
        return cols2 if n == 2 else cols5

    mock.columns.side_effect = _columns
    monkeypatch.setattr("app.st", mock)
    return mock


def test_get_db_creates_database(mock_st, tmp_path):
    from app import get_db
    import app as app_module
    original = app_module.DB_PATH
    app_module.DB_PATH = str(tmp_path / "test.db")
    mock_st.session_state = _SessionState()
    db = get_db()
    assert db is not None
    assert "db" in mock_st.session_state
    db.close()
    app_module.DB_PATH = original


def test_get_db_returns_existing(mock_st):
    from app import get_db
    sentinel = MagicMock()
    mock_st.session_state = _SessionState({"db": sentinel})
    result = get_db()
    assert result is sentinel


def test_render_add_task_form_empty_title(mock_st, db):
    from app import render_add_task_form
    mock_st.form.return_value.__enter__ = MagicMock(return_value=None)
    mock_st.form.return_value.__exit__ = MagicMock(return_value=False)
    mock_st.text_input.return_value = "   "  # whitespace-only
    mock_st.text_area.return_value = ""
    mock_st.selectbox.return_value = "medium"
    mock_st.form_submit_button.return_value = True
    render_add_task_form(db)
    mock_st.error.assert_called()


def test_render_add_task_form_title_too_long(mock_st, db):
    from app import render_add_task_form
    mock_st.text_input.return_value = "x" * 201
    mock_st.text_area.return_value = ""
    mock_st.selectbox.return_value = "medium"
    mock_st.form_submit_button.return_value = True
    render_add_task_form(db)
    mock_st.error.assert_called()


def test_render_add_task_form_desc_too_long(mock_st, db):
    from app import render_add_task_form
    mock_st.text_input.return_value = "Valid title"
    mock_st.text_area.return_value = "x" * 2001
    mock_st.selectbox.return_value = "medium"
    mock_st.form_submit_button.return_value = True
    render_add_task_form(db)
    mock_st.error.assert_called()


def test_render_add_task_form_success(mock_st, db):
    from app import render_add_task_form
    mock_st.text_input.return_value = "Buy milk"
    mock_st.text_area.return_value = "From the store"
    mock_st.selectbox.return_value = "high"
    mock_st.form_submit_button.return_value = True
    render_add_task_form(db)
    mock_st.success.assert_called()
    tasks = db.get_all_tasks()
    assert len(tasks) == 1
    assert tasks[0].title == "Buy milk"


def test_render_add_task_form_not_submitted(mock_st, db):
    from app import render_add_task_form
    mock_st.text_input.return_value = "Buy milk"
    mock_st.text_area.return_value = ""
    mock_st.selectbox.return_value = "medium"
    mock_st.form_submit_button.return_value = False
    render_add_task_form(db)
    mock_st.success.assert_not_called()
    mock_st.error.assert_not_called()


def test_render_task_list_empty(mock_st, db):
    from app import render_task_list
    render_task_list(db, [])
    mock_st.info.assert_called_once()


def test_render_task_list_with_tasks(mock_st, db):
    from app import render_task_list
    db.add_task(Task(title="Test task"))
    tasks = db.get_all_tasks()
    mock_st.checkbox.return_value = False
    mock_st.button.return_value = False
    render_task_list(db, tasks)
    mock_st.markdown.assert_called()


def test_render_task_list_complete_toggle(mock_st, db):
    from app import render_task_list
    task_id = db.add_task(Task(title="Toggle task"))
    tasks = db.get_all_tasks()
    # checkbox returns True (user checked it), task.completed is False
    mock_st.checkbox.return_value = True
    mock_st.button.return_value = False
    render_task_list(db, tasks)
    updated = db.get_task_by_id(task_id)
    assert updated.completed is True


def test_render_task_list_delete(mock_st, db):
    from app import render_task_list
    task_id = db.add_task(Task(title="Delete me"))
    tasks = db.get_all_tasks()
    mock_st.checkbox.return_value = False
    # First button call (Edit) returns False, second (Delete) returns True
    mock_st.button.side_effect = [False, True]
    render_task_list(db, tasks)
    assert db.get_task_by_id(task_id) is None


def test_render_edit_form_save(mock_st, db):
    from app import render_edit_form
    task_id = db.add_task(Task(title="Original"))
    task = db.get_task_by_id(task_id)
    mock_st.text_input.return_value = "Updated title"
    mock_st.text_area.return_value = "New desc"
    mock_st.selectbox.return_value = "high"
    # first form_submit_button (Save) returns True, second (Cancel) returns False
    mock_st.form_submit_button.side_effect = [True, False]
    render_edit_form(db, task)
    updated = db.get_task_by_id(task_id)
    assert updated.title == "Updated title"


def test_render_edit_form_empty_title(mock_st, db):
    from app import render_edit_form
    task_id = db.add_task(Task(title="Original"))
    task = db.get_task_by_id(task_id)
    mock_st.text_input.return_value = ""
    mock_st.text_area.return_value = ""
    mock_st.selectbox.return_value = "medium"
    mock_st.form_submit_button.side_effect = [True, False]
    render_edit_form(db, task)
    mock_st.error.assert_called()


def test_render_edit_form_cancel(mock_st, db):
    from app import render_edit_form
    task_id = db.add_task(Task(title="Original"))
    task = db.get_task_by_id(task_id)
    mock_st.text_input.return_value = "Changed"
    mock_st.text_area.return_value = ""
    mock_st.selectbox.return_value = "medium"
    # Save returns False, Cancel returns True
    mock_st.form_submit_button.side_effect = [False, True]
    render_edit_form(db, task)
    # Task should NOT be updated (cancel was pressed)
    unchanged = db.get_task_by_id(task_id)
    assert unchanged.title == "Original"


def test_render_sidebar_returns_values(mock_st, db):
    from app import render_sidebar
    mock_st.text_input.return_value = "search term"
    mock_st.radio.return_value = "Pending"
    mock_st.selectbox.return_value = "High"
    db.get_statistics()  # ensure db is populated for stats
    search_q, status, priority = render_sidebar(db)
    assert search_q == "search term"
    assert status == "Pending"
    assert priority == "High"


def test_main_runs(mock_st, tmp_path):
    from app import main
    import app as app_module
    original = app_module.DB_PATH
    app_module.DB_PATH = str(tmp_path / "main_test.db")
    mock_st.session_state = _SessionState()
    mock_st.text_input.return_value = ""
    mock_st.radio.return_value = "All"
    mock_st.selectbox.return_value = "All"
    main()
    mock_st.set_page_config.assert_called_once()
    app_module.DB_PATH = original
