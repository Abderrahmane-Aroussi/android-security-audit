import secrets
import bcrypt
import pymysql
from flask import Flask, request, jsonify

app = Flask(__name__)

def db():
    return pymysql.connect(host="127.0.0.1", user="labapp", password="labpass123",
                           database="lab", autocommit=True,
                           cursorclass=pymysql.cursors.DictCursor)

@app.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "")
    password = data.get("password", "")
    with db() as con, con.cursor() as cur:
        # FIXED (T3): parameterized query, no string concatenation
        cur.execute("SELECT id, password FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        # FIXED (T3): hashed password comparison
        if not user or not bcrypt.checkpw(password.encode(), user["password"].encode()):
            return jsonify(error="invalid credentials"), 401
        token = secrets.token_urlsafe(32)
        cur.execute("INSERT INTO tokens (token, user_id) VALUES (%s, %s)", (token, user["id"]))
    return jsonify(token=token, user_id=user["id"])

@app.get("/users/<int:user_id>")
def profile(user_id):
    token = request.headers.get("Authorization", "").removeprefix("Bearer ")
    with db() as con, con.cursor() as cur:
        cur.execute("SELECT user_id FROM tokens WHERE token = %s", (token,))
        row = cur.fetchone()
        # FIXED (T2): the token owner must match the requested profile
        if not row or row["user_id"] != user_id:
            return jsonify(error="unauthorized"), 401
        cur.execute("SELECT id, username, full_name, email FROM users WHERE id = %s", (user_id,))
        user = cur.fetchone()
    if not user:
        return jsonify(error="not found"), 404
    return jsonify(user)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
