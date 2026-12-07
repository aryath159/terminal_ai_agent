from api_client import (
    get_task_from_api ,
    add_task_to_api ,
    delete_task_from_api ,
    complete_task_in_api
)
print("Initial tasks:")
print(get_task_from_api())

print("\nAdding a task:")
print(add_task_to_api("Study cloud computing"))

print("\nCompleting task 2:")
print(complete_task_in_api(2))

print("\nDeleting task 1:")
print(delete_task_from_api(1))

print("\nFinal tasks:")
print(get_task_from_api())