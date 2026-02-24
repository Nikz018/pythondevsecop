"""
Sample Python Flask application for DevSecOps pipeline testing.
This app intentionally contains some security issues for scan demonstration.
"""

import os
import hashlib
from flask import Flask, request, jsonify

app = Flask(__name__)

# 🔴 SAST Finding: Hardcoded secret key (for demo purposes)
app.secret_key = "super-secret-key-do-not-use-in-prod"


@app.route("/")
def index():
    return jsonify({"message": "DevSecOps Demo App", "version": "1.0.0"})


@app.route("/api/health")
def health():
    return jsonify({"status": "healthy"})


@app.route("/api/users/<int:user_id>")
def get_user(user_id):
    """Fetch a user by ID."""
    # In a real app, this would query a database
    users = {
        1: {"id": 1, "name": "Alice", "role": "admin"},
        2: {"id": 2, "name": "Bob", "role": "user"},
    }
    user = users.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user)


@app.route("/api/search")
def search():
    """Search endpoint — safe parameterized usage."""
    query = request.args.get("q", "")
    # Safe: query is not injected into SQL/shell
    results = [u for u in ["Alice", "Bob", "Charlie"] if query.lower() in u.lower()]
    return jsonify({"query": query, "results": results})


@app.route("/api/hash")
def compute_hash():
    """
    Demo endpoint — note: MD5 flagged by SAST as weak (intentional demo).
    In production use SHA-256 or bcrypt for passwords.
    """
    data = request.args.get("data", "hello")
    # 🟡 SAST Warning: MD5 is weak — use SHA-256
    digest = hashlib.md5(data.encode()).hexdigest()
    return jsonify({"algorithm": "md5", "hash": digest})


@app.route("/api/safe-hash")
def compute_safe_hash():
    """Safe hashing using SHA-256."""
    data = request.args.get("data", "hello")
    digest = hashlib.sha256(data.encode()).hexdigest()
    return jsonify({"algorithm": "sha256", "hash": digest})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
