import html as html_lib
import streamlit as st
from database import TodoDatabase
from models import Task, Priority

import os
DB_PATH = os.path.join("data", "todos.db")


def get_db() -> TodoDatabase:
    if "db" not in st.session_state:
        data_dir = os.path.dirname(DB_PATH)
        if data_dir:
            os.makedirs(data_dir, exist_ok=True)
        st.session_state.db = TodoDatabase(DB_PATH)
    return st.session_state.db


def priority_badge(priority: Priority) -> str:
    colors = {Priority.HIGH: "🔴", Priority.MEDIUM: "🟡", Priority.LOW: "🟢"}
    return colors.get(priority, "⚪")


def render_add_task_form(db: TodoDatabase) -> None:
    st.subheader("Add New Task")
    with st.form("add_task_form", clear_on_submit=True):
        title = st.text_input("Title *", placeholder="What needs to be done?")
        description = st.text_area("Description", placeholder="Optional details...")
        priority = st.selectbox("Priority", ["medium", "high", "low"])
        submitted = st.form_submit_button("Add Task", use_container_width=True)
        if submitted:
            if not title.strip():
                st.error("Title is required.")
            elif len(title.strip()) > 200:
                st.error("Title must be 200 characters or fewer.")
            elif description.strip() and len(description.strip()) > 2000:
                st.error("Description must be 2000 characters or fewer.")
            else:
                db.add_task(Task(title=title.strip(), description=description.strip(), priority=Priority(priority)))
                st.success(f"Task '{title}' added!")
                st.rerun()


def render_task_list(db: TodoDatabase, tasks: list) -> None:
    if not tasks:
        st.info("No tasks found.")
        return

    for task in tasks:
        col1, col2, col3, col4, col5 = st.columns([0.5, 4, 1.5, 1, 1])
        with col1:
            done = st.checkbox("", value=task.completed, key=f"chk_{task.id}", label_visibility="collapsed")
            if done != task.completed:
                if done:
                    db.complete_task(task.id)
                else:
                    db.uncomplete_task(task.id)
                st.rerun()
        with col2:
            safe_title = html_lib.escape(task.title)
            title_md = f"~~{safe_title}~~" if task.completed else safe_title
            st.markdown(f"{priority_badge(task.priority)} {title_md}")
            if task.description:
                st.caption(html_lib.escape(task.description))
        with col3:
            st.caption(task.created_at.strftime("%b %d, %Y"))
        with col4:
            if st.button("Edit", key=f"edit_{task.id}", use_container_width=True):
                st.session_state[f"editing_{task.id}"] = True
                st.rerun()
        with col5:
            if st.button("Delete", key=f"del_{task.id}", use_container_width=True):
                st.session_state.pop(f"editing_{task.id}", None)
                db.delete_task(task.id)
                st.rerun()

        if st.session_state.get(f"editing_{task.id}"):
            render_edit_form(db, task)


def render_edit_form(db: TodoDatabase, task: Task) -> None:
    with st.form(f"edit_form_{task.id}"):
        st.subheader(f"Edit Task #{task.id}")
        new_title = st.text_input("Title", value=task.title)
        new_desc = st.text_area("Description", value=task.description)
        new_priority = st.selectbox(
            "Priority",
            ["medium", "high", "low"],
            index=["medium", "high", "low"].index(task.priority.value),
        )
        col_save, col_cancel = st.columns(2)
        with col_save:
            if st.form_submit_button("Save", use_container_width=True):
                if not new_title.strip():
                    st.error("Title is required.")
                elif len(new_title.strip()) > 200:
                    st.error("Title must be 200 characters or fewer.")
                elif new_desc.strip() and len(new_desc.strip()) > 2000:
                    st.error("Description must be 2000 characters or fewer.")
                else:
                    db.update_task(task.id, new_title.strip(), new_desc.strip(), Priority(new_priority))
                    st.session_state[f"editing_{task.id}"] = False
                    st.rerun()
        with col_cancel:
            if st.form_submit_button("Cancel", use_container_width=True):
                st.session_state[f"editing_{task.id}"] = False
                st.rerun()


def render_sidebar(db: TodoDatabase) -> tuple:
    with st.sidebar:
        st.title("Filters & Search")
        search_query = st.text_input("Search", placeholder="Search tasks...")
        st.divider()
        filter_status = st.radio("Status", ["All", "Pending", "Completed"])
        filter_priority = st.selectbox("Priority", ["All", "High", "Medium", "Low"])
        st.divider()
        stats = db.get_statistics()
        st.metric("Total", stats["total"])
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Done", stats["completed"])
        with col_b:
            st.metric("Pending", stats["pending"])
    return search_query, filter_status, filter_priority


def get_filtered_tasks(db: TodoDatabase, search_query: str, filter_status: str, filter_priority: str) -> list:
    if search_query.strip():
        tasks = db.search_tasks(search_query.strip())
    else:
        completed_filter = None
        if filter_status == "Pending":
            completed_filter = False
        elif filter_status == "Completed":
            completed_filter = True

        priority_filter = None
        if filter_priority != "All":
            priority_filter = Priority(filter_priority.lower())

        tasks = db.filter_tasks(completed=completed_filter, priority=priority_filter)
    return tasks


def main():
    st.set_page_config(page_title="Todo App", page_icon="✅", layout="wide")
    st.title("✅ Todo Application")

    db = get_db()
    search_query, filter_status, filter_priority = render_sidebar(db)

    render_add_task_form(db)
    st.divider()

    if search_query.strip() and (filter_status != "All" or filter_priority != "All"):
        st.info("Status and priority filters are ignored while searching.")
    tasks = get_filtered_tasks(db, search_query, filter_status, filter_priority)
    total = db.get_statistics()["total"]
    st.subheader(f"Tasks ({len(tasks)} shown of {total} total)")
    render_task_list(db, tasks)


if __name__ == "__main__":
    main()
