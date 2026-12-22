import secrets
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
        # VULNERABLE (T3): SQL built by string concatenation
        cur.execute("SELECT id FROM users WHERE username = '" + username +
                    "' AND password = '" + password + "'")
        user = cur.fetchone()
        if not user:
            return jsonify(error="invalid credentials"), 401
        token = secrets.token_urlsafe(32)
        cur.execute("INSERT INTO tokens (token, user_id) VALUES (%s, %s)", (token, user["id"]))
    return jsonify(token=token, user_id=user["id"])

@app.get("/users/<int:user_id>")
def profile(user_id):
    token = request.headers.get("Authorization", "").removeprefix("Bearer ")
    with db() as con, con.cursor() as cur:
        cur.execute("SELECT user_id FROM tokens WHERE token = %s", (token,))
        if not cur.fetchone():
            return jsonify(error="unauthorized"), 401
        # VULNERABLE (T2): no check that the token owner is user_id
        cur.execute("SELECT id, username, full_name, email FROM users WHERE id = %s", (user_id,))
        user = cur.fetchone()
    if not user:
        return jsonify(error="not found"), 404
    return jsonify(user)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
