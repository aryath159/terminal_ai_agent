from dotenv import load_dotenv
from google import genai

from api_client import (
    get_task_from_api ,
    add_task_to_api ,
    delete_task_from_api ,
    complete_task_in_api
)
from main  import get_tasks 
import json


load_dotenv()

client = genai.Client()




def to_jsonable(value):

    if hasattr(value , "model_dump"):
        return value.model_dump()

    elif isinstance(value , list) :
        return [to_jsonable(item) for item in value]

    elif isinstance(value , dict) :
        return {
            key : to_jsonable(item)
            for key , item in value.items()
        } 

    return value 

#tell gemini what function is available

function_registry = {
    "get_tasks": get_task_from_api,
    "add_task_for_ai": add_task_to_api,
    "complete_task_for_ai": complete_task_in_api,
    "delete_task_for_ai": delete_task_from_api
}

get_tasks_tool = {
    "type" : "function",
    "name" : "get_tasks",
    "description" : "Returns all task from task organizer.",
    "parameters" : {
        "type" : "object",
        "properties" : {}
    }
}

add_task_tool = {
    "type" : "function" ,
    "name" : "add_task_for_ai",
    "description" : "adds a new task to the task oraganizer.",
    "parameters" : {
        "type" : "object",
        "properties" : {
           "description" : {
             "type" : "string" ,
            "description" : "The description of the task to add"
           }
        }
    },
    # "required" : ["description"]
}

complete_task_tool = {
    "type" : "function" ,
    "name" : "complete_task_for_ai",
    "description" : "Marks a task as completed using its task ID.",
    "parameters" : {
        "type" : "object" ,
        "properties" :{
            "task_id" :{
                "type" : "integer" ,
                "description" : "The ID of the task to complete."
            }
        },
        "required" : ["task_id"]
    }
}

delete_task_tool = {
    "type": "function",
    "name": "delete_task_for_ai",
    "description": "Deletes a task using its task ID.",
    "parameters": {
        "type": "object",
        "properties": {
            "task_id": {
                "type": "integer",
                "description": "The ID of the task to delete."
            }
        },
        "required": ["task_id"]
    }
}

all_tools = [
    get_tasks_tool , 
    add_task_tool ,
    complete_task_tool ,
    delete_task_tool
]

#ask gemini to decide weather to call the function 
interaction = client.interactions.create(
    model="gemini-3.5-flash-lite",
    input = """
    Show me all my tasks.
    Add a task to learn machine learning.
    Mark Practice DSA as completed.
    Tell me the final task list.
    """,
    tools=all_tools
)

#check weather gemini requested a function call

max_tool_rounds = 10
tool_round = 0

previous_interaction_id = interaction.id
while True:

    if tool_round >= max_tool_rounds:
        print("Maximum tool-call rounds reached.")
        break

    tool_round += 1

    function_calls = [
        step for step in interaction.steps
        if step.type == "function_call"
    ]

    # No more function calls means Gemini has finished.
    if not function_calls:
        break

    function_results = []

    for step in function_calls:

        print("function requested " , step.name)

        function_to_call = function_registry.get(step.name)

        if function_to_call is None :
            result_data ={
                "success": False,
                "message": f"Unknown function: {step.name}"
            }

        else :

            try :
                result = function_to_call(**step.arguments)

                result_data = to_jsonable(result)


            except Exception as error :
                result_data = {
                    "success": False,
                    "message": str(error)
                }


        function_results.append({
            "type": "function_result",
            "name": step.name,
            "call_id": step.id,
            "result": json.dumps(result_data)
        })

    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite",
        previous_interaction_id=interaction.id,
        input=function_results,
        tools=all_tools
    )

print("\nGemini:", interaction.output_text)





