from flask import Flask, redirect, request, session, g
import datetime
import threading
import time
import os
import json

app = Flask(__name__)
app.secret_key = "zoomy-zoomedy-zoomy-zoomy-zooooom"

def load_json(filename, default):
    if os.path.exists(filename):
        with open(filename, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return default
    return default

def save_json(filename, data):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)

# UserData will now be managed via JSON file
# Initializing with Administrator if file doesn't exist
if not os.path.exists('users.json'):
    save_json('users.json', {"Administrator": {"pwd": "ADM1NRUL3Z", "rank": "[admin]"}})

@app.route('/', methods=["POST", "GET"])
def index():
    page = """<html>
    <head>
        <title>HMS Community Chat</title>
    </head>
    <body>
        <h1>HMS Community Chat</h1>
        <p>Create an account to start chatting!</p>
        <p><a href="/create"><button>Create an account</button></a></p>
        <p><a href="/login"><button>Log In</button></a></p>
    </body>
    </html>"""
    return page

@app.route('/create', methods=["POST", "GET"])
def create():
    page = """<html>
    <head>
        <title>Create an Account</title>
    </head>
    <body>
        <h1>Create an Account</h1>
        <form method="post" action="/log">
            <p>Username: <input type="text" name="username" required></p>
            <p>Password: <input type="text" name="password" required></p>
            <button type="submit">Create Account</button>
        </form>
    </body>
    </html>"""
    return page
    
@app.route('/login', methods=["POST", "GET"])
def login():
    page = """<html>
    <head>
        <title>Log In</title>
    </head>
    <body>
        <h1>Log In</h1>
        <form method="post" action="/loginHandler">
            <p>Username: <input type="text" name="username" required></p>
            <p>Password: <input type="password" name="password" required></p>
            <button type="submit">Log In</button>
        </form>
    </body>
    </html>"""
    return page

@app.route('/loginHandler', methods=["POST", "GET"])
def loginHandler():
    form = request.form
    username = form['username']
    password = form['password']
    users = load_json('users.json', {})
    
    try:
        if username in users and users[username]["pwd"] == password:
            session['username'] = username
            rank = users[username].get("rank", "reg")
            if rank == "[tribute]":
                return redirect("/reg")
            elif rank == "[admin]":
                return redirect("/admin")
            elif rank == "[Engineer]":
                return redirect("/engineer")
            else:
                return redirect("/reg")
        else:
            return "Invalid username or password", 401
    except Exception as e:
        return f"An error occurred: {str(e)}", 500

@app.route('/log', methods=["POST", "GET"])
def log():
    form = request.form
    username = form.get("username")
    password = form.get("password")
    if not username or not password:
        return "Username and password required", 400
    users = load_json('users.json', {})
    if username in users:
        return "User already exists", 400
    
    # Store in the same dictionary format as UserData
    users[username] = {
        "pwd": password,
        "rank": "[tribute]"
    }
    save_json('users.json', users)
    session["username"] = username
    return redirect("/reg")

@app.route('/reg', methods=['GET', 'POST'])
def reg():
    if 'username' not in session:
        return redirect('/login')
    content = ""
    if os.path.exists("chat.txt"):
        with open("chat.txt", "r") as f:
            content = f.read()
    return f"""<html>
    <head>
        <title>Replit Community Chat</title>
        <style>
            .button-link {{
                background: none;
                border: none;
                padding: 0;
                font: inherit;
                cursor: pointer;
                color: blue;
                text-decoration: underline;
            }}
        </style>
    </head>
    <body>
        <form action="/logout" method="post">
            <button type="submit" class="button-link">Logout</button>
        </form>
        <form action="/reload" method="post">
            <button type="submit" class="button-link">Reload Page</button>
        </form>
        <form method='post' action='/updatepage'>
            <p>Body Text: <input type='text' name='bodyText' required ></p>
            <button type="submit">Post</button>
        </form>
        <p>-----------------------</p>
        <p>{content}</p>
    </body>
    </html>"""

@app.route('/updatepage', methods=['POST'])
def updatepage():
    form = request.form
    users = load_json('users.json', {})
    username = session.get('username')
    rank = users.get(username, {}).get('rank', 'reg')
    
    page = f"""<h3>{rank} {username}:</h3>\n<p>{form["bodyText"]}</p>\n<p>----------------------------</p>\n"""
    count = load_json('posts_count.json', 0)
    count += 1
    save_json('posts_count.json', count)
    content = ""
    if os.path.exists("chat.txt"):
        with open("chat.txt", "r") as f:
            content = f.read()
    pageNewCont = page + content
    with open("chat.txt", "w") as f:
        f.write(pageNewCont)
    try:
        users = load_json('users.json', {})
        username = session.get('username')
        rank = users[username]["rank"]
        if rank == "[admin]":
            return redirect('/admin')
        elif rank == "[Engineer]":
            return redirect('/engineer')
        else:
            return redirect('/reg')
    except:
        return redirect('/login')

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if 'username' not in session:
        return redirect('/login')
    content = ""
    if os.path.exists("chat.txt"):
        with open("chat.txt", "r") as f:
            content = f.read()
    session['content'] = content
    return f"""<html>
    <head>
        <title>Replit Community Chat</title>
        <style>
            .button-link {{
                background: none;
                border: none;
                padding: 0;
                font: inherit;
                cursor: pointer;
                color: blue;
                text-decoration: underline;
            }}
        </style>
    </head>
    <body>
        <form action="/logout" method="post">
            <button type="submit" class="button-link">Logout</button>
        </form>
        <form action="/reloadAdmin" method="post">
            <button type="submit" class="button-link">Reload Page</button>
        </form>
        <form method='post' action='/updatepage'>
            <p>Body Text: <input type='text' name='bodyText' required ></p>
            <button type="submit">Post</button>
        </form>
        <form method='post' action='/ban'>
            <p>Username: <input type='text' name='username' required ></p>
            <button type="submit"> Ban </button>
        </form>
        <form method='post' action='/promote'>
            <p>Username: <input type='text' name='username' required ></p>
            <p>Rank: <input type='text' name='rank' required ></p>
            <button type="submit"> Promote </button>
        </form>
        <p>-----------------------</p>
        <p>{content}</p>
    </body>
    </html>"""

@app.route('/ban', methods=['GET', 'POST'])
def ban():
    if session.get("username") != "Administrator":
        return redirect('/login')
    form = request.form
    username = form.get("username")
    users = load_json('users.json', {})
    if username and username in users:
        users.pop(username)
        save_json('users.json', users)
    return redirect("/admin")

@app.route('/promote', methods=['POST'])
def promote():
    username = request.form.get("username")
    new_rank = request.form.get("rank")

    users = load_json('users.json', {})

    if username in users and new_rank:
        users[username]["rank"] = new_rank
        save_json('users.json', users)

    return redirect("/admin")

@app.route('/logout', methods=['POST', 'GET'])
def logout():
    session.clear()
    return redirect('/')

@app.route('/reloadAdmin', methods=['POST', 'GET'])
def reloadAdmin():
    return redirect('/admin')

@app.route('/reload', methods=['POST', 'GET'])
def reload():
    return redirect('/reg')

@app.route('/reloadEngineer', methods=['POST', 'GET'])
def reloadEngineer():
    return redirect('/engineer')

@app.route('/engineer', methods=['GET', 'POST'])
def engineer():
    if 'username' not in session:
        return redirect('/login')
    content = ""
    if os.path.exists("chat.txt"):
        with open("chat.txt", "r") as f:
            content = f.read()
    session['content'] = content
    return f"""<html>
    <head>
        <title>Replit Community Chat</title>
        <style>
            .button-link {{
                background: none;
                border: none;
                padding: 0;
                font: inherit;
                cursor: pointer;
                color: blue;
                text-decoration: underline;
            }}
        </style>
    </head>
    <body>
        <form action="/logout" method="post">
            <button type="submit" class="button-link">Logout</button>
        </form>
        <form action="/reloadEngineer" method="post">
            <button type="submit" class="button-link">Reload Page</button>
        </form>
        <form method='post' action='/updatepage'>
            <p>Body Text: <input type='text' name='bodyText' required ></p>
            <button type="submit">Post</button>
        </form>
        <form method='post' action='/promote'>
            <p>Username: <input type='text' name='username' required ></p>
            <p>Rank: <input type='text' name='rank' required ></p>
            <button type="submit"> Promote </button>
        </form>
        <form method='post' action='/clear'>
            <button type="submit"> Clear Chat </button>
        </form>
        <p>-----------------------</p>
        <p>{content}</p>
    </body>
    </html>"""

@app.route('/clear', methods=['POST'])
def clear():
    count = load_json('posts_count.json', 0)
    count = 0
    save_json('posts_count.json', count)
    with open("chat.txt", "w") as f:
        f.write("")
    
    return redirect("/engineer")


if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)
