import requests

API_BASE_URL = "http://127.0.0.1:8000"

def get_task_from_api() :
    response = requests.get(
        f"{API_BASE_URL}/tasks"
    )

    response.raise_for_status()
    return response.json()


def add_task_to_api(description : str) :
    response = requests.post(
        f"{API_BASE_URL}/tasks",
        json={"description" : description}
    )

    response.raise_for_status()
    return response.json()

def complete_task_in_api(task_id : int):

    response = requests.patch(
        f"{API_BASE_URL}/tasks/{task_id}"
    )

    response.raise_for_status()

    return response.json() 

def delete_task_from_api(task_id :int) :

    response = requests.delete(
        f"{API_BASE_URL}/tasks/{task_id}"
    )

    response.raise_for_status()

    return response.json() 