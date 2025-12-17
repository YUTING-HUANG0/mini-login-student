import os
import sqlite3
import html
from flask import Flask, request, jsonify

APP = Flask(__name__)
OWNER = os.getenv("OWNER", "412630369")
MODE = "patched"  
DB = "users.db"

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

    
    sql = "SELECT role FROM users WHERE username=? AND password=?"
    row = q_one_params(sql, (username, password))

    if row:
        return jsonify({"login": "ok", "owner": OWNER, "role": row[0]}), 200
    return jsonify({"login": "fail", "owner": OWNER}), 401

@APP.route("/comment", methods=["GET", "POST"])
def comment():
    if request.method == "POST":
        text = request.form.get("text", "")
        COMMENTS.append(text) 

    page = "<h2>Comments</h2><ul>"
    for c in COMMENTS:
        safe = html.escape(c)
        page += f"<li>{safe}</li>"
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
        "<h2>mini-login</h2>"
        f"<p id='owner'>Server Owner: {OWNER}</p>"
        "<ul>"
        "<li>Login: <a href='/login'>/login</a></li>"
        "<li>Comment: <a href='/comment'>/comment</a></li>"
        "<li>Health: <a href='/health'>/health</a></li>"
        "</ul>"
    )

if __name__ == "__main__":
    APP.run(host="0.0.0.0", port=5000, debug=False)