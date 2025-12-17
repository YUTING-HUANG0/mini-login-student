import os
import sqlite3
import html
from flask import Flask, request, jsonify

APP = Flask(__name__)
OWNER = os.getenv("OWNER", "UNKNOWN")
MODE = "patched"  # 修改為 patched 表示已修補
DB = "users.db"

# in-memory comments (demo)
COMMENTS = []

def q_one(sql: str):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(sql)
    row = cur.fetchone()
    conn.close()
    return row

def q_one_params(sql: str, params: tuple):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(sql, params)
    row = cur.fetchone()
    conn.close()
    return row

@APP.get("/health")
def health():
    return jsonify({
        "ok": True,
        "owner": OWNER,
        "version": MODE
    }), 200

@APP.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return (
            "<h2>Login</h2>"
            "<form method='POST'>"
            "Username: <input name='username'><br>"
            "Password: <input name='password' type='password'><br><br>"
            "<button type='submit'>Login</button>"
            "</form>"
            "<p><a href='/'>Back</a></p>"
        )

    username = request.form.get("username", "")
    password = request.form.get("password", "")

    # ==========================================================
    # 【修補完成】SQL Injection 修補
    # 使用參數化查詢，防止 ' OR '1'='1 攻擊
    # ==========================================================
    sql = "SELECT role FROM users WHERE username=? AND password=?"
    row = q_one_params(sql, (username, password))

    if row:
        return jsonify({"login": "ok", "owner": OWNER, "role": row[0]}), 200
    return jsonify({"login": "fail", "owner": OWNER}), 401

@APP.route("/comment", methods=["GET", "POST"])
def comment():
    # ==========================================================
    # 【修補完成】XSS 修補
    # 使用 html.escape 處理輸入，防止 <script> 執行
    # ==========================================================
    if request.method == "POST":
        text = request.form.get("text", "")
        # 在存入之前或輸出時做 escape。這裡我們選擇在存入時處理：
        safe_text = html.escape(text)
        COMMENTS.append(safe_text)

    page = "<h2>Comments</h2><ul>"
    for c in COMMENTS:
        # 這裡已經過 escape，可以安全輸出
        page += f"<li>{c}</li>"
    page += "</ul>"

    page += (
        "<form method='POST'>"
        "<input name='text' style='width: 360px'>"
        "<button type='submit'>Submit</button>"
        "</form>"
        "<p><a href='/'>Back</a></p>"
    )
    return page

@APP.get("/")
def index():
    return (
        "<h2>mini-login (Patched Version)</h2>"
        f"<p id='owner'>Server Owner: {OWNER}</p>"
        "<ul>"
        "<li>Login: <a href='/login'>/login</a></li>"
        "<li>Comment: <a href='/comment'>/comment</a></li>"
        "<li>Health: <a href='/health'>/health</a></li>"
        "</ul>"
    )

if __name__ == "__main__":
    APP.run(host="0.0.0.0", port=5000, debug=False)