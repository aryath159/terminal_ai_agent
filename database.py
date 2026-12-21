import sqlite3

#path helps to work with filesystem
from pathlib import Path 

# for closing the conncetion after transaction
from contextlib import closing


# __file__ points to current python file 
# .resolve changes it into path 
# .parent - gets the directory containing the file 
# then creates/points to  tasks.db file in it 
DB_PATH = Path(__file__).resolve().parent / "tasks.db"


# cretes a connction with sqlite db
# and return a connection object

def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_db():
    with closing(get_connection()) as conn :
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

            # question marks are place holders 
            conn.executemany(
                "INSERT INTO tasks (description , completed) VALUES (?,?)" ,
                [
                    ("study dbms" , 0),
                    ("Practice dsa" , 0),
                    ("revise python" , 1)
                ]
            )

def get_tasks_db():
    with closing(get_connection()) as conn :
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

    with closing(get_connection()) as conn :

        with conn :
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
    with closing(get_connection()) as conn :
        with conn :
                
            cursor = conn.execute(
                "UPDATE tasks SET completed = 1 WHERE id = ?",
                (task_id,)
            )

            # rowcount tells how many rows were affected by the sql operation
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
    with closing(get_connection()) as conn :

        with conn :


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
                "message" : f"task deleted successfully" ,
                "task_id" : task_id
            }



# sqlite3 

# pythons built in sqlite database module 
# it provides functionality such as retrive , insert , update and delete
# no need to install separate sqlite server
# database engine runs inside application process and stores its data in file 