#!/usr/bin/env python3
"""
Mock Flask application used when no real app entry point is found.
Provides basic routes for OWASP ZAP DAST scanning to target.
"""

import os
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)
PORT = int(os.environ.get("APP_PORT", 8080))

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head><title>DevSecOps Test App</title></head>
<body>
  <h1>DevSecOps Mock Application</h1>
  <p>This is a mock application for security scanning.</p>
  <nav>
    <a href="/login">Login</a> |
    <a href="/api/health">Health</a> |
    <a href="/api/users">Users API</a>
  </nav>
</body>
</html>
"""

LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html>
<head><title>Login</title></head>
<body>
  <h1>Login</h1>
  <form method="POST" action="/login">
    <label>Username: <input type="text" name="username"/></label><br/>
    <label>Password: <input type="password" name="password"/></label><br/>
    <button type="submit">Login</button>
  </form>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        # Intentionally basic for DAST testing
        if username == "admin":
            return jsonify({"status": "ok", "message": "Welcome"})
        return jsonify({"status": "error", "message": "Invalid credentials"}), 401
    return render_template_string(LOGIN_TEMPLATE)

@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "version": "1.0.0"})

@app.route("/api/users")
def users():
    return jsonify({
        "users": [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"},
        ]
    })

@app.route("/api/search")
def search():
    query = request.args.get("q", "")
    return jsonify({"query": query, "results": []})

if __name__ == "__main__":
    print(f"[mock_app] Starting mock server on port {PORT}...")
    app.run(host="0.0.0.0", port=PORT, debug=False)
