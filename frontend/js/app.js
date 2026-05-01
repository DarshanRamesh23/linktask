// AUTH

function showTab(tab) {
  document.getElementById('form-login').style.display    = tab === 'login'    ? 'block' : 'none';
  document.getElementById('form-register').style.display = tab === 'register' ? 'block' : 'none';
  document.getElementById('tab-login').classList.toggle('active',    tab === 'login');
  document.getElementById('tab-register').classList.toggle('active', tab === 'register');
}

function showMsg(text, type = 'error') {
  const el = document.getElementById('auth-msg');
  if (!el) return;
  el.textContent = text;
  el.className = 'msg ' + type;
}

async function handleLogin() {
  const email    = document.getElementById('login-email').value.trim();
  const password = document.getElementById('login-password').value;
  if (!email || !password) { showMsg('Fill in all fields'); return; }

  const data = await apiLogin(email, password);
  if (data.token) {
    localStorage.setItem('token', data.token);
    localStorage.setItem('user', JSON.stringify(data.user));
    window.location.href = 'dashboard.html';
  } else {
    showMsg(data.message || 'Login failed');
  }
}

async function handleRegister() {
  const username = document.getElementById('reg-username').value.trim();
  const email    = document.getElementById('reg-email').value.trim();
  const password = document.getElementById('reg-password').value;
  if (!username || !email || !password) { showMsg('Fill in all fields'); return; }

  const data = await apiRegister(username, email, password);
  if (data.message === 'User registered successfully') {
    showMsg('Account created! You can now login.', 'success');
    showTab('login');
  } else {
    showMsg(data.message || 'Registration failed');
  }
}

function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
  window.location.href = 'login.html';
}

// Redirect to login if no token on dashboard
if (window.location.pathname.includes('dashboard') && !localStorage.getItem('token')) {
  window.location.href = 'login.html';
}

// LINKS
async function loadLinks() {
  const data = await apiGetLinks();
  const list = document.getElementById('links-list');
  if (!list) return;

  if (!data.links || data.links.length === 0) {
    list.innerHTML = '<p class="empty">No links yet. Save your first one!</p>';
    return;
  }
  list.innerHTML = data.links.map(l => `
    <div class="link-card">
      <div class="link-title">${l.title || 'Untitled'}</div>
      <a href="${l.url}" target="_blank">${l.url}</a>
      <div class="tags">${l.tags ? '#' + l.tags.split(',').join(' #') : ''}</div>
      <div class="card-actions">
        <button class="btn-sm btn-danger" onclick="handleDeleteLink(${l.id})">Delete</button>
      </div>
    </div>`).join('');
}

async function handleAddLink() {
  const url   = document.getElementById('inp-url').value.trim();
  const title = document.getElementById('inp-title').value.trim();
  const tags  = document.getElementById('inp-tags').value.trim();
  if (!url) { alert('URL is required'); return; }
  await apiAddLink(url, title, tags);
  document.getElementById('inp-url').value   = '';
  document.getElementById('inp-title').value = '';
  document.getElementById('inp-tags').value  = '';
  loadLinks();
}

async function handleDeleteLink(id) {
  await apiDeleteLink(id);
  loadLinks();
}

// TASKS
async function loadTasks() {
  const data = await apiGetTasks();
  if (!data.tasks) return;

  // Clear all columns
  ['pending', 'in_progress', 'done'].forEach(s => {
    const col = document.getElementById('col-' + s);
    if (col) col.innerHTML = '';
  });

  data.tasks.forEach(t => {
    const col = document.getElementById('col-' + t.status);
    if (!col) return;
    const div = document.createElement('div');
    div.className = 'task-card';
    div.innerHTML = `
      <div>${t.title}</div>
      <div class="task-actions">
        ${t.status !== 'in_progress' ? `<button class="btn-sm" onclick="moveTask(${t.id},'in_progress')">→ Progress</button>` : ''}
        ${t.status !== 'done'        ? `<button class="btn-sm" onclick="moveTask(${t.id},'done')">✓ Done</button>`            : ''}
        <button class="btn-sm btn-danger" onclick="removeTask(${t.id})">Delete</button>
      </div>`;
    col.appendChild(div);
  });
}

async function handleAddTask() {
  const title = document.getElementById('inp-task').value.trim();
  if (!title) return;
  await apiAddTask(title);
  document.getElementById('inp-task').value = '';
  loadTasks();
}

async function moveTask(id, status) {
  await apiUpdateTask(id, status);
  loadTasks();
}

async function removeTask(id) {
  await apiDeleteTask(id);
  loadTasks();
}

// INIT dashboard
if (window.location.pathname.includes('dashboard')) {
  const user = JSON.parse(localStorage.getItem('user') || '{}');
  const navEl = document.getElementById('nav-username');
  if (navEl && user.username) navEl.textContent = 'Hi, ' + user.username;
  loadLinks();
  loadTasks();
}