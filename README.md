# LinkTask 🔗✅

A full-stack productivity web app to save links and manage tasks.

## Tech Stack
- **Backend:** Python, Flask, JWT Auth, bcrypt
- **Database:** MySQL
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Tools:** Git, Thunder Client, VS Code

## Features
- 🔐 Secure register/login with JWT tokens
- 🔗 Save links with title and tags
- ✅ Kanban task board (To Do → In Progress → Done)
- 🗑️ Delete links and tasks
- 👤 User isolation — everyone sees only their own data

## How to Run
1. `git clone https://github.com/DarshanRamesh23/linktask.git`
2. `cd linktask && python -m venv venv && venv\Scripts\activate`
3. `pip install -r requirements.txt`
4. Set up MySQL and run `database/schema.sql`
5. `python backend/app.py`
6. Open `frontend/login.html` with Live Server
