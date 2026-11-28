import sqlite3
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException

from src.database import get_db, init_db
from src.schemas import Task, TaskCreate, TaskUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Task Management API", lifespan=lifespan)


def get_task_or_404(conn: sqlite3.Connection, task_id: int) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        raise HTTPException(
            status_code=404, detail=f"Task with ID {task_id} does not exist"
        )
    return row


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task: TaskCreate, conn: sqlite3.Connection = Depends(get_db)):
    cursor = conn.execute(
        "INSERT INTO tasks (title, description, status) VALUES (?, ?, ?)",
        (task.title, task.description, task.status.value),
    )
    conn.commit()
    return dict(get_task_or_404(conn, cursor.lastrowid))


@app.get("/tasks", response_model=list[Task])
def list_tasks(conn: sqlite3.Connection = Depends(get_db)):
    rows = conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    return [dict(row) for row in rows]


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return dict(get_task_or_404(conn, task_id))


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(
    task_id: int, update: TaskUpdate, conn: sqlite3.Connection = Depends(get_db)
):
    get_task_or_404(conn, task_id)
    changes = update.model_dump(exclude_unset=True)
    if "status" in changes:
        changes["status"] = changes["status"].value
    if changes:
        # Column names come from the fixed TaskUpdate fields, never from the client.
        assignments = ", ".join(f"{column} = ?" for column in changes)
        conn.execute(
            f"UPDATE tasks SET {assignments} WHERE id = ?",
            (*changes.values(), task_id),
        )
        conn.commit()
    return dict(get_task_or_404(conn, task_id))


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, conn: sqlite3.Connection = Depends(get_db)):
    get_task_or_404(conn, task_id)
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    return {"message": "Task deleted"}
