import json
import azure.functions as func
from shared import task_store


def main(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps(task_store.get_all()),
        mimetype="application/json",
        status_code=200,
    )
