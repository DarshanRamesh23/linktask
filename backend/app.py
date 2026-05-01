from flask import Flask, request, jsonify
from flask_mysqldb import MySQL
import bcrypt
import jwt
import datetime
from functools import wraps
from flask_cors import CORS

app = Flask(__name__)

CORS(app)

# 🔐 SECRET KEY
app.config['SECRET_KEY'] = 'this_is_a_very_secure_secret_key_123456789'

# 🔹 MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'darshan'
app.config['MYSQL_PASSWORD'] = '1234'
app.config['MYSQL_DB'] = 'linktask'

mysql = MySQL(app)


# 🔹 HOME
@app.route('/')
def home():
    return "LinkTask Backend Running 🚀"


# 🔹 TEST DB
@app.route('/test-db')
def test_db():
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT 1")
        cur.close()
        return "Database connected!"
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# 🔐 TOKEN DECORATOR
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')

        if not auth_header:
            return jsonify({"message": "Token is missing"}), 401

        try:
            token = auth_header.split(" ")[1]
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user_id = data['user_id']

        except jwt.ExpiredSignatureError:
            return jsonify({"message": "Token expired"}), 401
        except:
            return jsonify({"message": "Invalid token"}), 401

        return f(current_user_id, *args, **kwargs)

    return decorated


# ==============================
# 🔐 AUTH APIs
# ==============================

@app.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')

        if not username or not email or not password:
            return jsonify({"message": "All fields are required"}), 400

        cur = mysql.connection.cursor()

        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        if cur.fetchone():
            cur.close()
            return jsonify({"message": "Email already registered"}), 409

        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        cur.execute(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
            (username, email, hashed_password.decode('utf-8'))
        )
        mysql.connection.commit()
        cur.close()

        return jsonify({"message": "User registered successfully"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({"message": "Email and password required"}), 400

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cur.fetchone()
        cur.close()

        if user:
            stored_password = user[3]

            if bcrypt.checkpw(password.encode('utf-8'), stored_password.encode('utf-8')):

                token = jwt.encode({
                    'user_id': user[0],
                    'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=2)
                }, app.config['SECRET_KEY'], algorithm="HS256")

                return jsonify({
                    "message": "Login successful",
                    "token": token,
                    "user": {
                        "id": user[0],
                        "username": user[1],
                        "email": user[2]
                    }
                }), 200

        return jsonify({"message": "Invalid credentials"}), 401

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# 🔐 PROFILE
@app.route('/profile', methods=['GET'])
@token_required
def profile(current_user_id):
    return jsonify({
        "message": "Protected route accessed",
        "user_id": current_user_id
    })


# ==============================
# 🚀 TASK APIs
# ==============================

@app.route('/tasks', methods=['POST'])
@token_required
def create_task(current_user_id):
    data = request.get_json()
    title = data.get('title')

    if not title:
        return jsonify({"message": "Task title is required"}), 400

    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO tasks (user_id, title, status) VALUES (%s, %s, %s)",
        (current_user_id, title, "pending")
    )
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "Task created successfully"}), 201


@app.route('/tasks', methods=['GET'])
@token_required
def get_tasks(current_user_id):
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT id, title, status, created_at FROM tasks WHERE user_id=%s",
        (current_user_id,)
    )
    tasks = cur.fetchall()
    cur.close()

    task_list = []
    for t in tasks:
        task_list.append({
            "id": t[0],
            "title": t[1],
            "status": t[2],
            "created_at": str(t[3])
        })

    return jsonify({"tasks": task_list})


@app.route('/tasks/<int:task_id>', methods=['PUT'])
@token_required
def update_task(current_user_id, task_id):
    data = request.get_json()
    status = data.get('status')

    cur = mysql.connection.cursor()
    cur.execute(
        "UPDATE tasks SET status=%s WHERE id=%s AND user_id=%s",
        (status, task_id, current_user_id)
    )
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "Task updated successfully"})


@app.route('/tasks/<int:task_id>', methods=['DELETE'])
@token_required
def delete_task(current_user_id, task_id):
    cur = mysql.connection.cursor()
    cur.execute(
        "DELETE FROM tasks WHERE id=%s AND user_id=%s",
        (task_id, current_user_id)
    )
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "Task deleted successfully"})


# ==============================
# 🔗 LINKS APIs (NEW)
# ==============================

# 🔹 CREATE LINK
@app.route('/links', methods=['POST'])
@token_required
def create_link(current_user_id):
    try:
        data = request.get_json()
        url = data.get('url')

        if not url:
            return jsonify({"message": "URL is required"}), 400

        summary = "Sample summary (AI coming next)"

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO links (user_id, url, summary) VALUES (%s, %s, %s)",
            (current_user_id, url, summary)
        )
        mysql.connection.commit()
        cur.close()

        return jsonify({"message": "Link saved successfully"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# 🔹 GET LINKS
@app.route('/links', methods=['GET'])
@token_required
def get_links(current_user_id):
    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT id, url, summary, created_at FROM links WHERE user_id=%s",
        (current_user_id,)
    )
    rows = cur.fetchall()
    cur.close()

    links = []
    for r in rows:
        links.append({
            "id": r[0],
            "url": r[1],
            "summary": r[2],
            "created_at": str(r[3])
        })

    return jsonify({"links": links})


# 🔻 RUN
if __name__ == '__main__':
    app.run(debug=True)