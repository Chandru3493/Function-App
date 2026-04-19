import azure.functions as func

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Task Manager</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Segoe UI', sans-serif;
      background: #f0f4f8;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 40px 16px;
    }
    header { margin-bottom: 32px; text-align: center; }
    header h1 { font-size: 2rem; color: #1e293b; }
    header p { color: #64748b; margin-top: 4px; }
    .card {
      background: #fff;
      border-radius: 12px;
      box-shadow: 0 2px 12px rgba(0,0,0,0.08);
      padding: 24px;
      width: 100%;
      max-width: 600px;
      margin-bottom: 24px;
    }
    .card h2 {
      font-size: 1rem;
      color: #475569;
      margin-bottom: 16px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .form-row { display: flex; flex-direction: column; gap: 10px; }
    input[type="text"], textarea {
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      padding: 10px 14px;
      font-size: 0.95rem;
      color: #1e293b;
      outline: none;
      transition: border 0.2s;
      width: 100%;
      font-family: inherit;
    }
    input[type="text"]:focus, textarea:focus { border-color: #6366f1; }
    textarea { resize: vertical; min-height: 72px; }
    button.btn-primary {
      background: #6366f1;
      color: #fff;
      border: none;
      border-radius: 8px;
      padding: 10px 20px;
      font-size: 0.95rem;
      cursor: pointer;
      transition: background 0.2s;
      align-self: flex-end;
    }
    button.btn-primary:hover { background: #4f46e5; }
    .filters { display: flex; gap: 8px; margin-bottom: 16px; }
    .filter-btn {
      border: 1px solid #e2e8f0;
      background: #fff;
      border-radius: 6px;
      padding: 6px 14px;
      font-size: 0.85rem;
      cursor: pointer;
      color: #475569;
      transition: all 0.2s;
    }
    .filter-btn.active, .filter-btn:hover { background: #6366f1; color: #fff; border-color: #6366f1; }
    #task-list { display: flex; flex-direction: column; gap: 10px; }
    .task-item {
      display: flex;
      align-items: flex-start;
      gap: 12px;
      padding: 14px;
      border: 1px solid #e2e8f0;
      border-radius: 10px;
      transition: background 0.2s;
      animation: fadeIn 0.2s ease;
    }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
    .task-item:hover { background: #f8fafc; }
    .task-item.completed .task-title { text-decoration: line-through; color: #94a3b8; }
    .task-check {
      width: 20px; height: 20px;
      border-radius: 50%;
      border: 2px solid #6366f1;
      cursor: pointer;
      flex-shrink: 0;
      margin-top: 2px;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: background 0.2s;
    }
    .task-item.completed .task-check { background: #6366f1; }
    .task-check::after { content: '✓'; color: #fff; font-size: 12px; display: none; }
    .task-item.completed .task-check::after { display: block; }
    .task-body { flex: 1; }
    .task-title { font-size: 0.95rem; color: #1e293b; font-weight: 500; }
    .task-desc { font-size: 0.82rem; color: #64748b; margin-top: 3px; }
    .task-delete { background: none; border: none; color: #94a3b8; cursor: pointer; font-size: 1.1rem; padding: 2px 6px; border-radius: 4px; transition: color 0.2s; }
    .task-delete:hover { color: #ef4444; }
    .empty-state { text-align: center; color: #94a3b8; padding: 32px 0; font-size: 0.95rem; }
    .stats { display: flex; gap: 16px; margin-top: 16px; font-size: 0.85rem; color: #64748b; }
    .stats span { font-weight: 600; color: #1e293b; }
  </style>
</head>
<body>
  <header>
    <h1>📋 Task Manager</h1>
    <p>Manage your tasks simply and efficiently</p>
  </header>
  <div class="card">
    <h2>Add New Task</h2>
    <div class="form-row">
      <input type="text" id="task-title" placeholder="Task title..."/>
      <textarea id="task-desc" placeholder="Description (optional)..."></textarea>
      <button class="btn-primary" onclick="addTask()">Add Task</button>
    </div>
  </div>
  <div class="card">
    <h2>Tasks</h2>
    <div class="filters">
      <button class="filter-btn active" onclick="setFilter('all', this)">All</button>
      <button class="filter-btn" onclick="setFilter('active', this)">Active</button>
      <button class="filter-btn" onclick="setFilter('completed', this)">Completed</button>
    </div>
    <div id="task-list"></div>
    <div class="stats">
      Total: <span id="stat-total">0</span> &nbsp;|&nbsp;
      Active: <span id="stat-active">0</span> &nbsp;|&nbsp;
      Done: <span id="stat-done">0</span>
    </div>
  </div>
  <script>
    const BASE = '/api';
    let tasks = [];
    let currentFilter = 'all';

    async function loadTasks() {
      const res = await fetch(`${BASE}/tasks`);
      tasks = await res.json();
      renderTasks();
    }

    async function addTask() {
      const title = document.getElementById('task-title').value.trim();
      const description = document.getElementById('task-desc').value.trim();
      if (!title) return;
      await fetch(`${BASE}/tasks`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title, description })
      });
      document.getElementById('task-title').value = '';
      document.getElementById('task-desc').value = '';
      loadTasks();
    }

    async function toggleTask(id) {
      await fetch(`${BASE}/tasks/${id}/toggle`, { method: 'PATCH' });
      loadTasks();
    }

    async function deleteTask(id) {
      await fetch(`${BASE}/tasks/${id}`, { method: 'DELETE' });
      loadTasks();
    }

    function setFilter(filter, btn) {
      currentFilter = filter;
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      renderTasks();
    }

    function renderTasks() {
      const list = document.getElementById('task-list');
      const filtered = tasks.filter(t => {
        if (currentFilter === 'active') return !t.completed;
        if (currentFilter === 'completed') return t.completed;
        return true;
      });
      document.getElementById('stat-total').textContent = tasks.length;
      document.getElementById('stat-active').textContent = tasks.filter(t => !t.completed).length;
      document.getElementById('stat-done').textContent = tasks.filter(t => t.completed).length;
      if (filtered.length === 0) {
        list.innerHTML = '<div class="empty-state">No tasks here 🎉</div>';
        return;
      }
      list.innerHTML = filtered.map(t => `
        <div class="task-item ${t.completed ? 'completed' : ''}">
          <div class="task-check" onclick="toggleTask('${t.id}')"></div>
          <div class="task-body">
            <div class="task-title">${esc(t.title)}</div>
            ${t.description ? `<div class="task-desc">${esc(t.description)}</div>` : ''}
          </div>
          <button class="task-delete" onclick="deleteTask('${t.id}')">✕</button>
        </div>`).join('');
    }

    function esc(s) {
      return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    }

    document.getElementById('task-title').addEventListener('keydown', e => {
      if (e.key === 'Enter') addTask();
    });

    loadTasks();
  </script>
</body>
</html>"""


def main(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse(HTML, mimetype="text/html", status_code=200)
