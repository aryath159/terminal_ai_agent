# this is backend 
# run it using the following cmd 
# uvicorn main:app --reload 

from fastapi import FastAPI 
from pydantic import BaseModel
from database import (
    initialize_db ,
    add_task_db ,
    get_tasks_db ,
    complete_task_db ,
    delete_task_db
)
app = FastAPI() 

class Task(BaseModel):
    id:int
    description: str
    completed: bool

class TaskCreate(BaseModel):
    description: str


initialize_db()



@app.get("/tasks")
def get_tasks():
    return get_tasks_db() 


@app.post("/tasks")
def add_task(task_data: TaskCreate):

    new_tasks = add_task_db(task_data.description)

    return {
        "message" : "Task added successfully",
        "task" : new_tasks
    }


@app.patch("/tasks/{task_id}")
def complete_task(task_id: int):
    
    return complete_task_db(task_id)





@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    return delete_task_db(task_id)

