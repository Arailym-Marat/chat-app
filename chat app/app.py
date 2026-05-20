from flask import Flask, render_template, request, session
from flask_socketio import SocketIO, emit
import random

app = Flask(__name__)
app.config["SECRET_KEY"] = "super_secret_chat_key_"

socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

users = {}

@app.route("/")
def index():
    return render_template("index.html")


@socketio.on("set_username")
def handle_username(data):
    username = data.get("username", f"User{random.randint(1000,9999)}").strip()
    session['username'] = username
    users[request.sid] = username
    
    emit("user_joined", {"username": username}, broadcast=True)
    emit("chat_message", f"{username} joined the chat", broadcast=True)


@socketio.on("chat_message")
def handle_message(msg):
    username = session.get('username', 'Anonymous')
    full_message = f"{username}: {msg}"
    
    print(f"Message from {username}: {msg}")
    emit("chat_message", full_message, broadcast=True)


@socketio.on("disconnect")
def handle_disconnect():
    username = users.pop(request.sid, None)
    if username:
        emit("chat_message", f"🔴 {username} left the chat", broadcast=True)


if __name__ == "__main__":
    print("Server running at http://127.0.0.1:5000")
    socketio.run(app, host="127.0.0.1", port=5000, debug=True)