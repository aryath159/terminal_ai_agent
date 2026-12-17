# this is backend 
# run it using the following cmd 
# uvicorn main:app --reload 

from fastapi import FastAPI 
from pydantic import BaseModel

app = FastAPI() 

class Task(BaseModel):
    id:int
    description: str
    completed: bool

class TaskCreate(BaseModel):
    description: str

tasks = [
    Task(id=1 , description="study dbms" , completed=False),
    Task(id=2, description="Practice DSA", completed=False),
    Task(id=3, description="Revise Python", completed=True)
]

@app.get("/tasks")
def get_tasks():
    return tasks 


@app.post("/tasks")
def add_task(task_data: TaskCreate):

    new_id = max(
        (task.id for task in tasks),
        default=0
    ) + 1

    new_task = Task(
        id=new_id,
        description=task_data.description,
        completed=False
    )

    tasks.append(new_task)

    return {
        "message": "Task added successfully",
        "task": new_task
    }

# def add_task_for_ai(description : str):
#     new_id = max(task.id for task in tasks) + 1 

#     new_task = Task(
#         id=new_id,
#         description=description,
#         completed=False
#     )

#     tasks.append(new_task)

#     return new_task

@app.patch("/tasks/{task_id}")
def complete_task(task_id: int):
    for task in tasks:
        if task.id == task_id:
            task.completed = True
            return {"message": "Task completed successfully"}

    return {"message": "Task not found"}


# def complete_task_for_ai(task_id : int) :

#     for task in tasks :
#         if task.id == task_id :
#             task.completed = True
#             return {
#                 "success" : True ,
#                 "message" : "Task marked as completed",
#                 "task" : task.model_dump()
#             }

#     return {
#         "success" : False ,
#         "message" : f"Task with ID {task_id} not found"
#     }



@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    for task in tasks:
        if task.id == task_id:
            tasks.remove(task)
            return {"message": "Task deleted successfully"}

    return {"message": "Task not found"}


# def delete_task_for_ai(task_id: int) :

#     for task in tasks :
#         if(task.id == task_id):
#             tasks.remove(task)

#             return {
#                 "success" : True ,
#                 "message" : "Task deleted successfully" ,
#                 "task_id" : task_id
#             }

#     return {
#         "success" : False ,
#         "message" : f"Task with Id {task_id} not found"
#     }
