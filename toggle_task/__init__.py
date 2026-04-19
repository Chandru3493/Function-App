import json
import azure.functions as func
from shared import task_store


def main(req: func.HttpRequest) -> func.HttpResponse:
    task_id = req.route_params.get("task_id")
    task = task_store.toggle(task_id)

    if task is None:
        return func.HttpResponse(
            json.dumps({"error": "Task not found"}),
            mimetype="application/json",
            status_code=404,
        )

    return func.HttpResponse(
        json.dumps(task),
        mimetype="application/json",
        status_code=200,
    )
