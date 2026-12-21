import sqlite3
from pathlib import Path 

DB_PATH = Path(__file__).resolve().parent / "tasks.db"

def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_db():
    with get_connection() as conn :
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL ,
                completed BOOLEAN NOT NULL DEFAULT 0
            ) 
            """)

        # insert initial tasks only when the database is empty.

        count = conn.execute(
            "SELECT COUNT(*) FROM tasks"
        ).fetchone()[0]


        if count == 0 :

            conn.executemany(
                "INSERT INTO tasks (description , completed) VALUES (?,?)" ,
                [
                    ("study dbms" , 0),
                    ("Practice dsa" , 0),
                    ("revise python" , 1)
                ]
            )

def get_tasks_db():
    with get_connection() as conn :
        rows = conn.execute(
            "SELECT id, description , completed FROM tasks"
        ).fetchall()

        return [
            {
                "id" : row[0],
                "description" : row[1] ,
                "completed" : bool(row[2])
            }

            for row in rows
        ]

def add_task_db(description : str):

    with get_connection() as conn :

        cursor = conn.execute(
            "INSERT INTO tasks (description , completed) VALUES (?,?)" ,
            (description , 0)
        )

        task_id = cursor.lastrowid 

        return {
            "id" : task_id ,
            "description" : description ,
            "completed" : False
        }


def complete_task_db(task_id : int) :
    with get_connection() as conn :
        cursor = conn.execute(
            "UPDATE tasks SET completed = 1 WHERE id = ?",
            (task_id,)
        )

        if cursor.rowcount == 0 :
            return {
                "success" : False ,
                "message" : f"task with task id {task_id} not found"
            }

        return {
            "success" : True ,
            "message" : f"task with task id {task_id} marked as completed" ,
            "task_id" : task_id
           
        }

def delete_task_db(task_id : int) :
    with get_connection() as conn :

        cursor = conn.execute(
            "DELETE FROM tasks WHERE id = ?" ,
            (task_id,)
        )

        
        if cursor.rowcount == 0 :
            return {
                "success" : False ,
                "message" : f"task with task id {task_id} not found"
            }

        return {
            "success" : True ,
            "message" : f"task with task id {task_id} deleted successfully" ,
            "task_id" : task_id
        }


initialize_db()
