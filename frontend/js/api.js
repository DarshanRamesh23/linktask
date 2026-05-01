const BASE = 'http://127.0.0.1:5000';

function getToken() {
  return localStorage.getItem('token');
}

function authHeaders() {
  return {
    'Content-Type': 'application/json',
    'Authorization': 'Bearer ' + getToken()
  };
}

// AUTH
async function apiRegister(username, email, password) {
  const res = await fetch(`${BASE}/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, email, password })
  });
  return res.json();
}

async function apiLogin(email, password) {
  const res = await fetch(`${BASE}/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });
  return res.json();
}

// LINKS
async function apiGetLinks() {
  const res = await fetch(`${BASE}/links`, { headers: authHeaders() });
  return res.json();
}

async function apiAddLink(url, title, tags) {
  const res = await fetch(`${BASE}/links`, {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify({ url, title, tags })
  });
  return res.json();
}

async function apiDeleteLink(id) {
  const res = await fetch(`${BASE}/links/${id}`, {
    method: 'DELETE',
    headers: authHeaders()
  });
  return res.json();
}

// TASKS
async function apiGetTasks() {
  const res = await fetch(`${BASE}/tasks`, { headers: authHeaders() });
  return res.json();
}

async function apiAddTask(title) {
  const res = await fetch(`${BASE}/tasks`, {
    method: 'POST',
    headers: authHeaders(),
    body: JSON.stringify({ title })
  });
  return res.json();
}

async function apiUpdateTask(id, status) {
  const res = await fetch(`${BASE}/tasks/${id}`, {
    method: 'PUT',
    headers: authHeaders(),
    body: JSON.stringify({ status })
  });
  return res.json();
}

async function apiDeleteTask(id) {
  const res = await fetch(`${BASE}/tasks/${id}`, {
    method: 'DELETE',
    headers: authHeaders()
  });
  return res.json();
}