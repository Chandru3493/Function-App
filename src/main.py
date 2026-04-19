from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from typing import Optional
import uuid

app = FastAPI(title="Task Manager API")
templates = Jinja2Templates(directory="src/templates")

# In-memory task store
tasks: dict = {}


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/tasks")
async def get_tasks():
    return JSONResponse(list(tasks.values()))


@app.post("/api/tasks")
async def create_task(title: str = Form(...), description: Optional[str] = Form("")):
    task_id = str(uuid.uuid4())[:8]
    task = {
        "id": task_id,
        "title": title,
        "description": description,
        "completed": False,
    }
    tasks[task_id] = task
    return JSONResponse(task, status_code=201)


@app.patch("/api/tasks/{task_id}/toggle")
async def toggle_task(task_id: str):
    if task_id not in tasks:
        return JSONResponse({"error": "Task not found"}, status_code=404)
    tasks[task_id]["completed"] = not tasks[task_id]["completed"]
    return JSONResponse(tasks[task_id])


@app.delete("/api/tasks/{task_id}")
async def delete_task(task_id: str):
    if task_id not in tasks:
        return JSONResponse({"error": "Task not found"}, status_code=404)
    del tasks[task_id]
    return JSONResponse({"message": "Task deleted"})


@app.get("/health")
async def health():
    return {"status": "ok"}
