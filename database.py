import sqlite3
from typing import List, Optional
from models import Task, Priority


class TodoDatabase:
    def __init__(self, db_path: str = "todos.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._create_tables()

    def _create_tables(self) -> None:
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                completed INTEGER DEFAULT 0,
                priority TEXT DEFAULT 'medium',
                created_at TEXT NOT NULL
            )
        """)
        self.conn.commit()

    def add_task(self, task: Task) -> int:
        d = task.to_dict()
        cursor = self.conn.execute(
            "INSERT INTO tasks (title, description, completed, priority, created_at) VALUES (?, ?, ?, ?, ?)",
            (d["title"], d["description"], d["completed"], d["priority"], d["created_at"]),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_all_tasks(self) -> List[Task]:
        cursor = self.conn.execute(
            "SELECT id, title, description, completed, priority, created_at FROM tasks ORDER BY created_at DESC"
        )
        return [Task.from_row(row) for row in cursor.fetchall()]

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        cursor = self.conn.execute(
            "SELECT id, title, description, completed, priority, created_at FROM tasks WHERE id = ?",
            (task_id,),
        )
        row = cursor.fetchone()
        return Task.from_row(row) if row else None

    def update_task(self, task_id: int, title: str, description: str, priority: Priority) -> None:
        self.conn.execute(
            "UPDATE tasks SET title = ?, description = ?, priority = ? WHERE id = ?",
            (title, description, priority.value, task_id),
        )
        self.conn.commit()

    def delete_task(self, task_id: int) -> None:
        self.conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()

    def complete_task(self, task_id: int) -> None:
        self.conn.execute("UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,))
        self.conn.commit()

    def uncomplete_task(self, task_id: int) -> None:
        self.conn.execute("UPDATE tasks SET completed = 0 WHERE id = ?", (task_id,))
        self.conn.commit()

    def search_tasks(self, query: str) -> List[Task]:
        escaped = query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{escaped}%"
        cursor = self.conn.execute(
            """SELECT id, title, description, completed, priority, created_at FROM tasks
               WHERE LOWER(title) LIKE LOWER(?) ESCAPE '\\' OR LOWER(description) LIKE LOWER(?) ESCAPE '\\'
               ORDER BY created_at DESC""",
            (pattern, pattern),
        )
        return [Task.from_row(row) for row in cursor.fetchall()]

    def filter_tasks(
        self,
        completed: Optional[bool] = None,
        priority: Optional[Priority] = None,
    ) -> List[Task]:
        conditions = ["1=1"]
        params = []
        if completed is not None:
            conditions.append("completed = ?")
            params.append(1 if completed else 0)
        if priority is not None:
            conditions.append("priority = ?")
            params.append(priority.value)
        where = " AND ".join(conditions)
        # where is built from hardcoded literals only; user values flow through ? params
        cursor = self.conn.execute(
            f"SELECT id, title, description, completed, priority, created_at FROM tasks WHERE {where} ORDER BY created_at DESC",  # nosec B608
            params,
        )
        return [Task.from_row(row) for row in cursor.fetchall()]

    def get_statistics(self) -> dict:
        total = self.conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        completed = self.conn.execute("SELECT COUNT(*) FROM tasks WHERE completed = 1").fetchone()[0]
        by_priority = {}
        for row in self.conn.execute("SELECT priority, COUNT(*) FROM tasks GROUP BY priority").fetchall():
            by_priority[row[0]] = row[1]
        return {
            "total": total,
            "completed": completed,
            "pending": total - completed,
            "by_priority": by_priority,
        }

    def close(self) -> None:
        self.conn.close()
