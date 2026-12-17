from dotenv import load_dotenv
from google import genai

from api_client import (
    get_task_from_api ,
    add_task_to_api ,
    delete_task_from_api ,
    complete_task_in_api
)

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

# print("reply from gemini \n" , interaction)
# print("\n")
# print("\ninteraction.steps \n" , interaction.steps)
# print("\ninteraction.id \n" , interaction.id)
# print("\ninteraction.previous_interaction_id \n" , interaction.previous_interaction_id)
#print("\ncall_id\n", interaction.FunctionCallStep)
#check weather gemini requested a function call


previous_interaction_id = None


def run_agent(user_prompt) :

    global previous_interaction_id

    interaction_args = {
        "model":"gemini-3.5-flash-lite",
        "input" : user_prompt ,
        "tools" : all_tools
    }

    if previous_interaction_id is not None :
        interaction_args["previous_interaction_id"] = previous_interaction_id

    interaction = client.interactions.create(**interaction_args)

    max_tool_rounds = 10
    tool_round = 0

        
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

            function_to_call = function_registry.get(step.name)

            if function_to_call is None :
                result_data = {
                    "success": False,
                    "message": f"Unknown function: {step.name}"
                }

            else :

                try :
                   
                    if step.name == "delete_task_for_ai" :
                        
                        
                        confirmation = input(
                            f"Ai agent : Are u sure u want to delete task id {step.arguments['task_id']} ? (yes/no): "
                        )

                        if confirmation.strip().lower() in ["yes" , "y"] :
                            result = function_to_call(**step.arguments)
                            result_data = to_jsonable(result)
                        else :
                            result_data = {
                                "success": False,
                                "message": "Deletion cancelled by the user."
                            }
                    
                    else :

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

            #print("\nfunction_results\n" , function_results)

        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            previous_interaction_id=interaction.id,
            input=function_results,
            tools=all_tools
        )

    previous_interaction_id = interaction.id
    return interaction.output_text


while True :

    user_prompt = input("\nYou : ")

    if user_prompt.lower() in ["exit" , "quit" , "q"] :
        print("AI agent : good bye")
        break 

    if not user_prompt.strip() :
        continue 

    try :
        response = run_agent(user_prompt)
        print("\nAi agent : " , response)

    except Exception as error :
        print("\n Something went wrong: " , error)





