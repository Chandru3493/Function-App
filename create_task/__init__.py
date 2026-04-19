import json
import azure.functions as func
from shared import task_store


def main(req: func.HttpRequest) -> func.HttpResponse:
    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse(
            json.dumps({"error": "Invalid JSON body"}),
            mimetype="application/json",
            status_code=400,
        )

    title = body.get("title", "").strip()
    if not title:
        return func.HttpResponse(
            json.dumps({"error": "title is required"}),
            mimetype="application/json",
            status_code=400,
        )

    task = task_store.create(title, body.get("description", ""))
    return func.HttpResponse(
        json.dumps(task),
        mimetype="application/json",
        status_code=201,
    )
