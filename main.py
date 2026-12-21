# this is backend 
# run it using the following cmd 
# uvicorn main:app --reload 

from fastapi import FastAPI 

# pydantic helps us to validate the incoming data 
from pydantic import BaseModel

# for handling errors which propagated from database.py th main.py
import sqlite3
from fastapi import HTTPException


from database import (
    initialize_db ,
    add_task_db ,
    get_tasks_db ,
    complete_task_db ,
    delete_task_db
)

# creates fastapi application instance
app = FastAPI() 



# pydantic model
class TaskCreate(BaseModel):
    description: str

# this will create the task table if it does not exits
# if - task table is not their and we perform db operation on it 
# it will throw error 
initialize_db()

# @ is called decorators - fastapi uses it register routes 


# this end point is retriving all tasks 
# get_tasks_db function gets all tasks from db and then 
# it will return the array of objects , 
# fastapi converts returned python data into json http response
@app.get("/tasks")
def get_tasks():

    try : 
        tasks = get_tasks_db()
        return tasks 

    except sqlite3.Error as e :

        print("Database error : " , e)

        raise HTTPException(
            status_code=500,
            detail="failed to retrive tasks"
        )




# the fronend sends a request to add a task and provides its description
# task_data: TaskCreate : this line tells fastapi to do validation 
# the req body should be as expected by the pydantic model
# the incoming json is converted to python object

@app.post("/tasks")
def add_task(task_data: TaskCreate):

    

    try :
        new_tasks = add_task_db(task_data.description)

        return {
            "message" : "Task added successfully",
            "task" : new_tasks
        }
    except sqlite3.Error as e :
        print("Database error :" , e)

        raise HTTPException(
            status_code=500,
            detail="Failed to add task"
        )




# client sends the req - PATCH /tasks/2 
# here 2 is the task id - which has to marked completed
@app.patch("/tasks/{task_id}")
def complete_task(task_id: int):
    
    return complete_task_db(task_id)





@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    return delete_task_db(task_id)



# main.py and database.py work together to maintain the backend of the project
#
# fastapi is web framework for building apis 
# uvicorn is the server which listens to incoming requests 
# and delivers them to fast api

# main:app tells uvicorn to find main.py file and then find var app in it 
# and then serve it

# 