import uuid

# In-memory store shared across function invocations within the same worker process
tasks: dict = {}


def get_all() -> list:
    return list(tasks.values())


def create(title: str, description: str = "") -> dict:
    task_id = str(uuid.uuid4())[:8]
    task = {
        "id": task_id,
        "title": title,
        "description": description,
        "completed": False,
    }
    tasks[task_id] = task
    return task


def toggle(task_id: str) -> dict | None:
    if task_id not in tasks:
        return None
    tasks[task_id]["completed"] = not tasks[task_id]["completed"]
    return tasks[task_id]


def delete(task_id: str) -> bool:
    if task_id not in tasks:
        return False
    del tasks[task_id]
    return True
