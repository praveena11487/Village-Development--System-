from flask import Flask, request, redirect, url_for, render_template_string
import sqlite3
import os

app = Flask(__name__)

DATABASE = "village.db"
BACKGROUND_IMAGE = "village_background.jpg"


# =========================================================
# DATABASE
# =========================================================

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS villagers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT,
            occupation TEXT,
            address TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            subject TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'Pending'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schemes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            eligibility TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            location TEXT,
            status TEXT
        )
    """)

    conn.commit()
    conn.close()


# =========================================================
# COMMON HTML
# =========================================================

BASE_HTML = """
<!DOCTYPE html>
<html lang="en">

<head>

    <meta charset="UTF-8">

    <meta name="viewport"
          content="width=device-width, initial-scale=1.0">

    <title>Village Development System</title>

    <style>

        * {
            box-sizing: border-box;
        }

        html {
            scroll-behavior: smooth;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            color: #183b24;

            /*
                Put village_background.jpg in the same folder
                as this Python file.
            */

            background-image:
                linear-gradient(
                    rgba(240, 255, 240, 0.78),
                    rgba(230, 250, 235, 0.82)
                ),
                url("/background");

            background-size: cover;
            background-position: center;
            background-attachment: fixed;
            min-height: 100vh;

            overflow-x: hidden;
        }


        /* =================================================
           ANIMATED BACKGROUND
           ================================================= */

        .nature-background {
            position: fixed;
            inset: 0;
            pointer-events: none;
            z-index: -1;
            overflow: hidden;
        }


        /* CLOUDS */

        .cloud {
            position: absolute;
            width: 150px;
            height: 55px;

            background: rgba(255, 255, 255, 0.75);

            border-radius: 100px;

            filter: blur(1px);

            animation: cloudMove 45s linear infinite;
        }

        .cloud::before,
        .cloud::after {
            content: "";
            position: absolute;

            background: rgba(255, 255, 255, 0.75);

            border-radius: 50%;
        }

        .cloud::before {
            width: 70px;
            height: 70px;
            left: 25px;
            top: -35px;
        }

        .cloud::after {
            width: 90px;
            height: 90px;
            right: 20px;
            top: -45px;
        }

        .cloud1 {
            top: 10%;
            left: -200px;
        }

        .cloud2 {
            top: 25%;
            left: -400px;
            transform: scale(0.7);
            animation-duration: 60s;
        }

        .cloud3 {
            top: 5%;
            left: -600px;
            transform: scale(0.5);
            animation-duration: 75s;
        }

        @keyframes cloudMove {

            from {
                transform: translateX(-250px);
            }

            to {
                transform: translateX(calc(100vw + 500px));
            }

        }


        /* =================================================
           BIRDS
           ================================================= */

        .bird {
            position: absolute;

            font-size: 28px;

            animation:
                birdFly 18s linear infinite,
                birdFloat 1s ease-in-out infinite;
        }

        .bird1 {
            top: 17%;
            left: -80px;
        }

        .bird2 {
            top: 30%;
            left: -160px;
            animation-delay: 5s;
        }

        .bird3 {
            top: 12%;
            left: -250px;
            animation-delay: 9s;
        }

        @keyframes birdFly {

            0% {
                transform: translateX(-100px);
            }

            100% {
                transform: translateX(calc(100vw + 300px));
            }

        }

        @keyframes birdFloat {

            0%, 100% {
                margin-top: 0;
            }

            50% {
                margin-top: -12px;
            }

        }


        /* =================================================
           BUTTERFLIES
           ================================================= */

        .butterfly {
            position: absolute;

            font-size: 25px;

            animation:
                butterflyMove 14s ease-in-out infinite;
        }

        .butterfly1 {
            left: 10%;
            top: 55%;
        }

        .butterfly2 {
            left: 75%;
            top: 65%;
            animation-delay: 4s;
        }

        .butterfly3 {
            left: 45%;
            top: 75%;
            animation-delay: 7s;
        }

        @keyframes butterflyMove {

            0% {
                transform:
                    translate(0, 0)
                    rotate(-10deg);
            }

            25% {
                transform:
                    translate(50px, -40px)
                    rotate(15deg);
            }

            50% {
                transform:
                    translate(100px, 20px)
                    rotate(-10deg);
            }

            75% {
                transform:
                    translate(40px, 70px)
                    rotate(15deg);
            }

            100% {
                transform:
                    translate(0, 0)
                    rotate(-10deg);
            }

        }


        /* =================================================
           FALLING LEAVES
           ================================================= */

        .leaf {
            position: absolute;

            top: -50px;

            font-size: 25px;

            animation: leafFall linear infinite;
        }

        .leaf1 {
            left: 15%;
            animation-duration: 9s;
        }

        .leaf2 {
            left: 35%;
            animation-duration: 12s;
            animation-delay: 3s;
        }

        .leaf3 {
            left: 60%;
            animation-duration: 10s;
            animation-delay: 5s;
        }

        .leaf4 {
            left: 85%;
            animation-duration: 14s;
            animation-delay: 2s;
        }

        @keyframes leafFall {

            0% {
                transform:
                    translateY(-50px)
                    rotate(0deg);
                opacity: 0;
            }

            15% {
                opacity: 1;
            }

            50% {
                transform:
                    translate(100px, 50vh)
                    rotate(180deg);
            }

            100% {
                transform:
                    translate(-80px, 110vh)
                    rotate(360deg);
                opacity: 0;
            }

        }


        /* =================================================
           NAVBAR
           ================================================= */

        nav {
            position: sticky;
            top: 0;
            z-index: 1000;

            background:
                linear-gradient(
                    135deg,
                    rgba(15, 94, 47, 0.96),
                    rgba(37, 135, 73, 0.96)
                );

            padding: 18px;

            text-align: center;

            box-shadow:
                0 5px 20px rgba(0, 60, 20, 0.3);

            backdrop-filter: blur(10px);
        }

        nav h2 {
            color: white;
            margin: 0 0 15px;
            font-size: 25px;

            animation: titleGlow 3s ease-in-out infinite;
        }

        @keyframes titleGlow {

            0%, 100% {
                text-shadow: 0 0 5px rgba(255,255,255,.2);
            }

            50% {
                text-shadow:
                    0 0 18px rgba(255,255,255,.8);
            }

        }

        nav a {
            color: white;
            text-decoration: none;

            margin: 5px;
            padding: 10px 15px;

            display: inline-block;

            border-radius: 25px;

            transition:
                transform .3s,
                background .3s,
                box-shadow .3s;
        }

        nav a:hover {
            background: rgba(255,255,255,.2);

            transform:
                translateY(-4px)
                scale(1.05);

            box-shadow:
                0 5px 15px rgba(0,0,0,.2);
        }


        /* =================================================
           CONTAINER
           ================================================= */

        .container {
            width: 92%;
            max-width: 1200px;

            margin: 35px auto;

            min-height: 600px;

            animation: pageEnter .8s ease;
        }

        @keyframes pageEnter {

            from {
                opacity: 0;
                transform: translateY(30px);
            }

            to {
                opacity: 1;
                transform: translateY(0);
            }

        }


        h1 {
            color: #125b31;

            font-size: 34px;

            text-shadow:
                1px 2px 3px rgba(0,0,0,.15);
        }

        h2 {
            color: #176b3a;
        }


        /* =================================================
           GLASS PANELS
           ================================================= */

        .glass {
            background:
                rgba(255,255,255,.78);

            backdrop-filter:
                blur(12px);

            -webkit-backdrop-filter:
                blur(12px);

            border:
                1px solid rgba(255,255,255,.7);

            box-shadow:
                0 10px 30px rgba(0,70,30,.15);
        }


        /* =================================================
           DASHBOARD
           ================================================= */

        .dashboard {

            display: grid;

            grid-template-columns:
                repeat(auto-fit, minmax(190px, 1fr));

            gap: 20px;

            margin: 30px 0;
        }

        .card {

            background:
                rgba(255,255,255,.85);

            backdrop-filter: blur(10px);

            padding: 25px;

            text-align: center;

            border-radius: 18px;

            border:
                1px solid rgba(255,255,255,.8);

            box-shadow:
                0 8px 25px rgba(0,70,30,.15);

            transition:
                transform .35s ease,
                box-shadow .35s ease;

            animation: cardAppear .7s ease both;
        }

        .card:hover {

            transform:
                translateY(-12px)
                scale(1.03);

            box-shadow:
                0 18px 40px
                rgba(0,90,40,.3);
        }

        .card h2 {

            font-size: 38px;

            margin: 10px;

            color: #138044;
        }

        .card p {

            font-size: 18px;

            font-weight: bold;
        }

        @keyframes cardAppear {

            from {
                opacity: 0;
                transform: translateY(30px);
            }

            to {
                opacity: 1;
                transform: translateY(0);
            }

        }


        /* =================================================
           BUTTONS
           ================================================= */

        .button,
        button {

            background:
                linear-gradient(
                    135deg,
                    #176b3a,
                    #249653
                );

            color: white;

            padding: 11px 18px;

            border: none;

            border-radius: 25px;

            text-decoration: none;

            cursor: pointer;

            display: inline-block;

            font-weight: bold;

            transition:
                transform .25s,
                box-shadow .25s,
                background .25s;
        }

        .button:hover,
        button:hover {

            transform:
                translateY(-3px)
                scale(1.04);

            box-shadow:
                0 8px 18px
                rgba(0,80,30,.3);
        }

        .edit {
            background:
                linear-gradient(
                    135deg,
                    #2874a6,
                    #3d9bd0
                );
        }

        .delete {
            background:
                linear-gradient(
                    135deg,
                    #c0392b,
                    #e04d3e
                );
        }


        /* =================================================
           TABLE
           ================================================= */

        .table-container {
            overflow-x: auto;

            background:
                rgba(255,255,255,.8);

            border-radius: 15px;

            padding: 10px;

            backdrop-filter: blur(10px);
        }

        table {

            width: 100%;

            margin-top: 25px;

            border-collapse: collapse;

            background:
                rgba(255,255,255,.92);

            border-radius: 12px;

            overflow: hidden;
        }

        th {

            background:
                linear-gradient(
                    135deg,
                    #176b3a,
                    #249653
                );

            color: white;
        }

        th,
        td {

            padding: 12px;

            border: 1px solid #ddd;

            text-align: left;
        }

        tr {

            transition:
                background .2s,
                transform .2s;
        }

        tr:hover {

            background: #eaffef;

        }


        /* =================================================
           FORMS
           ================================================= */

        form {

            background:
                rgba(255,255,255,.85);

            backdrop-filter: blur(12px);

            padding: 25px;

            max-width: 650px;

            border-radius: 18px;

            box-shadow:
                0 10px 30px
                rgba(0,70,30,.15);
        }

        label {

            display: block;

            margin-top: 15px;

            font-weight: bold;

            color: #176b3a;
        }

        input,
        select,
        textarea {

            width: 100%;

            padding: 12px;

            margin-top: 6px;

            border:
                2px solid #d6e8db;

            border-radius: 10px;

            background: rgba(255,255,255,.9);

            transition:
                border .25s,
                box-shadow .25s,
                transform .25s;
        }

        input:focus,
        select:focus,
        textarea:focus {

            outline: none;

            border-color: #249653;

            box-shadow:
                0 0 0 4px
                rgba(36,150,83,.15);

            transform: scale(1.01);
        }

        textarea {
            resize: vertical;
        }


        /* =================================================
           SCHEMES
           ================================================= */

        .scheme-container {

            display: grid;

            grid-template-columns:
                repeat(auto-fit, minmax(280px, 1fr));

            gap: 25px;
        }

        .scheme {

            background:
                rgba(255,255,255,.86);

            backdrop-filter: blur(10px);

            padding: 25px;

            border-left:
                6px solid #176b3a;

            border-radius: 15px;

            box-shadow:
                0 6px 20px rgba(0,70,30,.15);

            transition:
                transform .4s,
                box-shadow .4s;
        }

        .scheme:hover {

            transform:
                translateY(-12px)
                rotate(1deg);

            box-shadow:
                0 18px 35px
                rgba(0,80,30,.28);
        }


        /* =================================================
           PROJECTS
           ================================================= */

        .project {

            background:
                rgba(255,255,255,.86);

            backdrop-filter: blur(10px);

            margin: 20px 0;

            padding: 25px;

            border-left:
                6px solid #176b3a;

            border-radius: 15px;

            box-shadow:
                0 6px 20px rgba(0,70,30,.15);

            transition:
                transform .35s,
                box-shadow .35s;
        }

        .project:hover {

            transform:
                translateX(8px)
                translateY(-5px);

            box-shadow:
                0 15px 30px
                rgba(0,80,30,.25);
        }


        /* =================================================
           STATUS
           ================================================= */

        .pending {
            color: #d68910;
            font-weight: bold;
        }

        .progress {
            color: #2874a6;
            font-weight: bold;
        }

        .resolved {
            color: #1e8449;
            font-weight: bold;
        }


        /* =================================================
           INFO BOX
           ================================================= */

        .info-box {

            background:
                rgba(255,255,255,.82);

            backdrop-filter: blur(12px);

            padding: 25px;

            margin-top: 30px;

            border-radius: 18px;

            box-shadow:
                0 8px 25px
                rgba(0,70,30,.13);

            transition:
                transform .3s;
        }

        .info-box:hover {

            transform:
                translateY(-5px);
        }

        .info-box li {
            margin: 10px 0;
        }


        /* =================================================
           FOOTER
           ================================================= */

        footer {

            margin-top: 60px;

            background:
                linear-gradient(
                    135deg,
                    #0d512b,
                    #176b3a
                );

            color: white;

            text-align: center;

            padding: 25px;
        }


        /* =================================================
           MOBILE
           ================================================= */

        @media (max-width: 600px) {

            nav a {
                display: block;
            }

            nav h2 {
                font-size: 20px;
            }

            .container {
                width: 95%;
            }

            h1 {
                font-size: 27px;
            }

            th,
            td {
                font-size: 14px;
            }

            .bird {
                font-size: 20px;
            }

        }


        /* =================================================
           REDUCED MOTION
           ================================================= */

        @media (prefers-reduced-motion: reduce) {

            *,
            *::before,
            *::after {
                animation-duration: .01ms !important;
                animation-iteration-count: 1 !important;
                scroll-behavior: auto !important;
                transition-duration: .01ms !important;
            }

        }

    </style>

</head>


<body>


<!-- =====================================================
     ANIMATED NATURE ELEMENTS
     ===================================================== -->

<div class="nature-background">

    <div class="cloud cloud1"></div>
    <div class="cloud cloud2"></div>
    <div class="cloud cloud3"></div>

    <div class="bird bird1">🕊️</div>
    <div class="bird bird2">🕊️</div>
    <div class="bird bird3">🕊️</div>

    <div class="butterfly butterfly1">🦋</div>
    <div class="butterfly butterfly2">🦋</div>
    <div class="butterfly butterfly3">🦋</div>

    <div class="leaf leaf1">🍃</div>
    <div class="leaf leaf2">🍂</div>
    <div class="leaf leaf3">🍃</div>
    <div class="leaf leaf4">🍂</div>

</div>


<!-- =====================================================
     NAVIGATION
     ===================================================== -->

<nav>

    <h2>🌱 Village Development System</h2>

    <a href="/">🏠 Home</a>

    <a href="/villagers">👨‍👩‍👧 Villagers</a>

    <a href="/complaints">📢 Complaints</a>

    <a href="/schemes">🏛 Government Schemes</a>

    <a href="/projects">🏗 Development Projects</a>

</nav>


<div class="container">

    {{ content|safe }}

</div>


<footer>

    <p>
        🌿 Village Development System © 2026
    </p>

    <p>
        Building a greener and better village 🌱
    </p>

</footer>


</body>

</html>
"""


# =========================================================
# BACKGROUND IMAGE
# =========================================================

@app.route("/background")
def background():

    if os.path.exists(BACKGROUND_IMAGE):

        from flask import send_file

        return send_file(BACKGROUND_IMAGE)

    return "", 404


# =========================================================
# HOME
# =========================================================

@app.route("/")
def index():

    conn = get_db()

    villagers = conn.execute(
        "SELECT COUNT(*) AS count FROM villagers"
    ).fetchone()["count"]

    complaints = conn.execute(
        "SELECT COUNT(*) AS count FROM complaints"
    ).fetchone()["count"]

    pending = conn.execute(
        "SELECT COUNT(*) AS count FROM complaints "
        "WHERE status='Pending'"
    ).fetchone()["count"]

    resolved = conn.execute(
        "SELECT COUNT(*) AS count FROM complaints "
        "WHERE status='Resolved'"
    ).fetchone()["count"]

    schemes = conn.execute(
        "SELECT COUNT(*) AS count FROM schemes"
    ).fetchone()["count"]

    projects = conn.execute(
        "SELECT COUNT(*) AS count FROM projects"
    ).fetchone()["count"]

    completed = conn.execute(
        "SELECT COUNT(*) AS count FROM projects "
        "WHERE status='Completed'"
    ).fetchone()["count"]

    conn.close()

    content = f"""

    <h1>🌄 Village Development Dashboard</h1>

    <div class="info-box">

        <h2>Welcome to Our Village 🌿</h2>

        <p>
            Welcome to the Village Development Management System.
            This system helps manage village residents, complaints,
            government schemes and development projects.
        </p>

        <p>
            Together we can create a greener, cleaner and
            better-connected village.
        </p>

    </div>


    <div class="dashboard">

        <div class="card">
            <h2>{villagers}</h2>
            <p>👨‍👩‍👧 Villagers</p>
        </div>

        <div class="card">
            <h2>{complaints}</h2>
            <p>📢 Total Complaints</p>
        </div>

        <div class="card">
            <h2>{pending}</h2>
            <p>⏳ Pending Complaints</p>
        </div>

        <div class="card">
            <h2>{resolved}</h2>
            <p>✅ Resolved Complaints</p>
        </div>

        <div class="card">
            <h2>{schemes}</h2>
            <p>🏛 Government Schemes</p>
        </div>

        <div class="card">
            <h2>{projects}</h2>
            <p>🏗 Development Projects</p>
        </div>

        <div class="card">
            <h2>{completed}</h2>
            <p>🎯 Completed Projects</p>
        </div>

    </div>


    <div class="info-box">

        <h2>🌱 System Features</h2>

        <ul>

            <li>👥 Village resident management</li>

            <li>📢 Complaint registration and tracking</li>

            <li>✏️ Edit and delete records</li>

            <li>🏛 Government scheme management</li>

            <li>🏗 Development project monitoring</li>

            <li>📊 Village development dashboard</li>

            <li>💾 Centralized SQLite database</li>

            <li>📝 Digital record management</li>

        </ul>

    </div>


    <div class="info-box">

        <h2>🌿 Village Development Priorities</h2>

        <ul>

            <li>💧 Improve drinking water facilities</li>

            <li>🛣 Repair and maintain village roads</li>

            <li>💡 Install and maintain street lights</li>

            <li>♻️ Improve sanitation and waste management</li>

            <li>🌾 Support farmers and agricultural activities</li>

            <li>📚 Improve education facilities</li>

            <li>🏥 Improve healthcare services</li>

            <li>💼 Create employment opportunities</li>

        </ul>

    </div>


    <div class="info-box">

        <h2>📞 Village Development Office</h2>

        <p>
            <b>Location:</b>
            Village Panchayat Office
        </p>

        <p>
            <b>Phone:</b>
            98765 43210
        </p>

        <p>
            <b>Email:</b>
            villagedevelopment@gmail.com
        </p>

        <p>
            <b>Office Hours:</b>
            9:00 AM - 5:00 PM
        </p>

    </div>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# VILLAGERS
# =========================================================

@app.route("/villagers")
def villagers():

    conn = get_db()

    data = conn.execute("""
        SELECT * FROM villagers
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    rows = ""

    for v in data:

        rows += f"""

        <tr>

            <td>{v['id']}</td>

            <td>{v['name']}</td>

            <td>{v['age'] or ''}</td>

            <td>{v['gender'] or ''}</td>

            <td>{v['phone'] or ''}</td>

            <td>{v['occupation'] or ''}</td>

            <td>{v['address'] or ''}</td>

            <td>

                <a class="button edit"
                   href="/edit_villager/{v['id']}">
                   ✏️ Edit
                </a>

                <a class="button delete"
                   href="/delete_villager/{v['id']}"
                   onclick="return confirm('Delete this villager?')">
                   🗑 Delete
                </a>

            </td>

        </tr>

        """

    content = f"""

    <h1>👨‍👩‍👧 Village Residents</h1>

    <a class="button"
       href="/add_villager">
       ➕ Add New Villager
    </a>

    <div class="table-container">

    <table>

        <tr>

            <th>ID</th>
            <th>Name</th>
            <th>Age</th>
            <th>Gender</th>
            <th>Phone</th>
            <th>Occupation</th>
            <th>Address</th>
            <th>Action</th>

        </tr>

        {rows}

    </table>

    </div>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# ADD VILLAGER
# =========================================================

@app.route("/add_villager", methods=["GET", "POST"])
def add_villager():

    if request.method == "POST":

        conn = get_db()

        conn.execute("""
            INSERT INTO villagers
            (name, age, gender, phone, occupation, address)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            request.form["name"],
            request.form["age"],
            request.form["gender"],
            request.form["phone"],
            request.form["occupation"],
            request.form["address"]
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("villagers"))

    content = """

    <h1>➕ Add Villager</h1>

    <form method="POST">

        <label>Name</label>

        <input type="text"
               name="name"
               required>


        <label>Age</label>

        <input type="number"
               name="age"
               min="0">


        <label>Gender</label>

        <select name="gender">

            <option>Male</option>
            <option>Female</option>
            <option>Other</option>

        </select>


        <label>Phone</label>

        <input type="text"
               name="phone">


        <label>Occupation</label>

        <input type="text"
               name="occupation">


        <label>Address</label>

        <textarea name="address"
                  rows="4"></textarea>


        <br><br>

        <button type="submit">
            🌱 Add Villager
        </button>

    </form>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# EDIT VILLAGER
# =========================================================

@app.route("/edit_villager/<int:id>", methods=["GET", "POST"])
def edit_villager(id):

    conn = get_db()

    villager = conn.execute(
        "SELECT * FROM villagers WHERE id=?",
        (id,)
    ).fetchone()

    if villager is None:

        conn.close()

        return "Villager not found"

    if request.method == "POST":

        conn.execute("""
            UPDATE villagers

            SET name=?,
                age=?,
                gender=?,
                phone=?,
                occupation=?,
                address=?

            WHERE id=?
        """, (
            request.form["name"],
            request.form["age"],
            request.form["gender"],
            request.form["phone"],
            request.form["occupation"],
            request.form["address"],
            id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("villagers"))

    conn.close()

    content = f"""

    <h1>✏️ Edit Villager</h1>

    <form method="POST">

        <label>Name</label>

        <input type="text"
               name="name"
               value="{villager['name']}"
               required>


        <label>Age</label>

        <input type="number"
               name="age"
               value="{villager['age'] or ''}">


        <label>Gender</label>

        <select name="gender">

            <option {'selected' if villager['gender']=='Male' else ''}>
                Male
            </option>

            <option {'selected' if villager['gender']=='Female' else ''}>
                Female
            </option>

            <option {'selected' if villager['gender']=='Other' else ''}>
                Other
            </option>

        </select>


        <label>Phone</label>

        <input type="text"
               name="phone"
               value="{villager['phone'] or ''}">


        <label>Occupation</label>

        <input type="text"
               name="occupation"
               value="{villager['occupation'] or ''}">


        <label>Address</label>

        <textarea name="address"
                  rows="4">{villager['address'] or ''}</textarea>


        <br><br>

        <button type="submit">
            💾 Update Villager
        </button>

        <a class="button"
           href="/villagers">
           Cancel
        </a>

    </form>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# DELETE VILLAGER
# =========================================================

@app.route("/delete_villager/<int:id>")
def delete_villager(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM villagers WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("villagers"))


# =========================================================
# COMPLAINTS
# =========================================================

@app.route("/complaints")
def complaints():

    conn = get_db()

    data = conn.execute("""
        SELECT * FROM complaints
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    rows = ""

    for c in data:

        if c["status"] == "Pending":
            status_class = "pending"

        elif c["status"] == "In Progress":
            status_class = "progress"

        else:
            status_class = "resolved"

        rows += f"""

        <tr>

            <td>{c['id']}</td>

            <td>{c['name']}</td>

            <td>{c['subject']}</td>

            <td>{c['description']}</td>

            <td class="{status_class}">
                {c['status']}
            </td>

            <td>

                <a class="button edit"
                   href="/edit_complaint/{c['id']}">
                   ✏️ Edit
                </a>

                <a class="button delete"
                   href="/delete_complaint/{c['id']}"
                   onclick="return confirm('Delete this complaint?')">
                   🗑 Delete
                </a>

                <br><br>

                <a href="/update_complaint/{c['id']}/In Progress">
                    🔵 In Progress
                </a>

                <br><br>

                <a href="/update_complaint/{c['id']}/Resolved">
                    🟢 Resolved
                </a>

            </td>

        </tr>

        """

    content = f"""

    <h1>📢 Village Complaints</h1>

    <a class="button"
       href="/add_complaint">
       ➕ Register Complaint
    </a>

    <div class="table-container">

    <table>

        <tr>

            <th>ID</th>
            <th>Name</th>
            <th>Subject</th>
            <th>Description</th>
            <th>Status</th>
            <th>Action</th>

        </tr>

        {rows}

    </table>

    </div>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# ADD COMPLAINT
# =========================================================

@app.route("/add_complaint", methods=["GET", "POST"])
def add_complaint():

    if request.method == "POST":

        conn = get_db()

        conn.execute("""
            INSERT INTO complaints
            (name, subject, description, status)
            VALUES (?, ?, ?, 'Pending')
        """, (
            request.form["name"],
            request.form["subject"],
            request.form["description"]
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("complaints"))

    content = """

    <h1>📢 Register Complaint</h1>

    <form method="POST">

        <label>Villager Name</label>

        <input type="text"
               name="name"
               required>


        <label>Complaint Subject</label>

        <input type="text"
               name="subject"
               required>


        <label>Description</label>

        <textarea name="description"
                  rows="6"
                  required></textarea>


        <br><br>

        <button type="submit">
            📢 Submit Complaint
        </button>

    </form>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# EDIT COMPLAINT
# =========================================================

@app.route("/edit_complaint/<int:id>", methods=["GET", "POST"])
def edit_complaint(id):

    conn = get_db()

    complaint = conn.execute(
        "SELECT * FROM complaints WHERE id=?",
        (id,)
    ).fetchone()

    if complaint is None:

        conn.close()

        return "Complaint not found"

    if request.method == "POST":

        conn.execute("""
            UPDATE complaints

            SET name=?,
                subject=?,
                description=?,
                status=?

            WHERE id=?
        """, (
            request.form["name"],
            request.form["subject"],
            request.form["description"],
            request.form["status"],
            id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("complaints"))

    conn.close()

    content = f"""

    <h1>✏️ Edit Complaint</h1>

    <form method="POST">

        <label>Villager Name</label>

        <input type="text"
               name="name"
               value="{complaint['name']}"
               required>


        <label>Complaint Subject</label>

        <input type="text"
               name="subject"
               value="{complaint['subject']}"
               required>


        <label>Description</label>

        <textarea name="description"
                  rows="6">{complaint['description'] or ''}</textarea>


        <label>Status</label>

        <select name="status">

            <option {'selected' if complaint['status']=='Pending' else ''}>
                Pending
            </option>

            <option {'selected' if complaint['status']=='In Progress' else ''}>
                In Progress
            </option>

            <option {'selected' if complaint['status']=='Resolved' else ''}>
                Resolved
            </option>

        </select>


        <br><br>

        <button type="submit">
            💾 Update Complaint
        </button>

        <a class="button"
           href="/complaints">
           Cancel
        </a>

    </form>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# UPDATE COMPLAINT STATUS
# =========================================================

@app.route("/update_complaint/<int:id>/<status>")
def update_complaint(id, status):

    allowed_status = [
        "Pending",
        "In Progress",
        "Resolved"
    ]

    if status not in allowed_status:
        return "Invalid status"

    conn = get_db()

    conn.execute("""
        UPDATE complaints
        SET status=?
        WHERE id=?
    """, (
        status,
        id
    ))

    conn.commit()
    conn.close()

    return redirect(url_for("complaints"))


# =========================================================
# DELETE COMPLAINT
# =========================================================

@app.route("/delete_complaint/<int:id>")
def delete_complaint(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM complaints WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("complaints"))


# =========================================================
# GOVERNMENT SCHEMES
# =========================================================

@app.route("/schemes")
def schemes():

    conn = get_db()

    data = conn.execute("""
        SELECT * FROM schemes
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    cards = ""

    for s in data:

        cards += f"""

        <div class="scheme">

            <h2>🏛 {s['name']}</h2>

            <p>
                {s['description']}
            </p>

            <p>
                <b>Eligibility:</b>
                {s['eligibility']}
            </p>

            <a class="button edit"
               href="/edit_scheme/{s['id']}">
               ✏️ Edit
            </a>

            <a class="button delete"
               href="/delete_scheme/{s['id']}"
               onclick="return confirm('Delete this scheme?')">
               🗑 Delete
            </a>

        </div>

        """

    content = f"""

    <h1>🏛 Government Schemes</h1>

    <a class="button"
       href="/add_scheme">
       ➕ Add Government Scheme
    </a>

    <br><br>

    <div class="scheme-container">

        {cards}

    </div>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# ADD SCHEME
# =========================================================

@app.route("/add_scheme", methods=["GET", "POST"])
def add_scheme():

    if request.method == "POST":

        conn = get_db()

        conn.execute("""
            INSERT INTO schemes
            (name, description, eligibility)
            VALUES (?, ?, ?)
        """, (
            request.form["name"],
            request.form["description"],
            request.form["eligibility"]
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("schemes"))

    content = """

    <h1>➕ Add Government Scheme</h1>

    <form method="POST">

        <label>Scheme Name</label>

        <input type="text"
               name="name"
               required>


        <label>Description</label>

        <textarea name="description"
                  rows="5"></textarea>


        <label>Eligibility</label>

        <textarea name="eligibility"
                  rows="4"></textarea>


        <br><br>

        <button type="submit">
            🏛 Add Scheme
        </button>

    </form>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# EDIT SCHEME
# =========================================================

@app.route("/edit_scheme/<int:id>", methods=["GET", "POST"])
def edit_scheme(id):

    conn = get_db()

    scheme = conn.execute(
        "SELECT * FROM schemes WHERE id=?",
        (id,)
    ).fetchone()

    if scheme is None:

        conn.close()

        return "Scheme not found"

    if request.method == "POST":

        conn.execute("""
            UPDATE schemes

            SET name=?,
                description=?,
                eligibility=?

            WHERE id=?
        """, (
            request.form["name"],
            request.form["description"],
            request.form["eligibility"],
            id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("schemes"))

    conn.close()

    content = f"""

    <h1>✏️ Edit Government Scheme</h1>

    <form method="POST">

        <label>Scheme Name</label>

        <input type="text"
               name="name"
               value="{scheme['name']}"
               required>


        <label>Description</label>

        <textarea name="description"
                  rows="5">{scheme['description'] or ''}</textarea>


        <label>Eligibility</label>

        <textarea name="eligibility"
                  rows="4">{scheme['eligibility'] or ''}</textarea>


        <br><br>

        <button type="submit">
            💾 Update Scheme
        </button>

        <a class="button"
           href="/schemes">
           Cancel
        </a>

    </form>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# DELETE SCHEME
# =========================================================

@app.route("/delete_scheme/<int:id>")
def delete_scheme(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM schemes WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("schemes"))


# =========================================================
# DEVELOPMENT PROJECTS
# =========================================================

@app.route("/projects")
def projects():

    conn = get_db()

    data = conn.execute("""
        SELECT * FROM projects
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    cards = ""

    for p in data:

        cards += f"""

        <div class="project">

            <h2>🏗 {p['name']}</h2>

            <p>
                {p['description']}
            </p>

            <p>
                <b>Location:</b>
                {p['location']}
            </p>

            <p>
                <b>Status:</b>
                {p['status']}
            </p>

            <a class="button edit"
               href="/edit_project/{p['id']}">
               ✏️ Edit
            </a>

            <a class="button delete"
               href="/delete_project/{p['id']}"
               onclick="return confirm('Delete this project?')">
               🗑 Delete
            </a>

        </div>

        """

    content = f"""

    <h1>🏗 Village Development Projects</h1>

    <a class="button"
       href="/add_project">
       ➕ Add Development Project
    </a>

    <br><br>

    {cards}

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# ADD PROJECT
# =========================================================

@app.route("/add_project", methods=["GET", "POST"])
def add_project():

    if request.method == "POST":

        conn = get_db()

        conn.execute("""
            INSERT INTO projects
            (name, description, location, status)
            VALUES (?, ?, ?, ?)
        """, (
            request.form["name"],
            request.form["description"],
            request.form["location"],
            request.form["status"]
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("projects"))

    content = """

    <h1>➕ Add Development Project</h1>

    <form method="POST">

        <label>Project Name</label>

        <input type="text"
               name="name"
               required>


        <label>Description</label>

        <textarea name="description"
                  rows="5"></textarea>


        <label>Location</label>

        <input type="text"
               name="location">


        <label>Status</label>

        <select name="status">

            <option>Planned</option>

            <option>In Progress</option>

            <option>Completed</option>

        </select>


        <br><br>

        <button type="submit">
            🏗 Add Project
        </button>

    </form>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# EDIT PROJECT
# =========================================================

@app.route("/edit_project/<int:id>", methods=["GET", "POST"])
def edit_project(id):

    conn = get_db()

    project = conn.execute(
        "SELECT * FROM projects WHERE id=?",
        (id,)
    ).fetchone()

    if project is None:

        conn.close()

        return "Project not found"

    if request.method == "POST":

        conn.execute("""
            UPDATE projects

            SET name=?,
                description=?,
                location=?,
                status=?

            WHERE id=?
        """, (
            request.form["name"],
            request.form["description"],
            request.form["location"],
            request.form["status"],
            id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("projects"))

    conn.close()

    content = f"""

    <h1>✏️ Edit Development Project</h1>

    <form method="POST">

        <label>Project Name</label>

        <input type="text"
               name="name"
               value="{project['name']}"
               required>


        <label>Description</label>

        <textarea name="description"
                  rows="5">{project['description'] or ''}</textarea>


        <label>Location</label>

        <input type="text"
               name="location"
               value="{project['location'] or ''}">


        <label>Status</label>

        <select name="status">

            <option {'selected' if project['status']=='Planned' else ''}>
                Planned
            </option>

            <option {'selected' if project['status']=='In Progress' else ''}>
                In Progress
            </option>

            <option {'selected' if project['status']=='Completed' else ''}>
                Completed
            </option>

        </select>


        <br><br>

        <button type="submit">
            💾 Update Project
        </button>

        <a class="button"
           href="/projects">
           Cancel
        </a>

    </form>

    """

    return render_template_string(
        BASE_HTML,
        content=content
    )


# =========================================================
# DELETE PROJECT
# =========================================================

@app.route("/delete_project/<int:id>")
def delete_project(id):

    conn = get_db()

    conn.execute(
        "DELETE FROM projects WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("projects"))


# =========================================================
# SAMPLE DATA
# =========================================================

def add_sample_data():

    conn = get_db()


    # -----------------------------------------------------
    # SAMPLE VILLAGERS
    # -----------------------------------------------------

    count = conn.execute(
        "SELECT COUNT(*) FROM villagers"
    ).fetchone()[0]

    if count == 0:

        villagers = [

            (
                "Ravi Kumar",
                42,
                "Male",
                "9876543210",
                "Farmer",
                "North Street"
            ),

            (
                "Priya",
                35,
                "Female",
                "9876543211",
                "Teacher",
                "Main Road"
            ),

            (
                "Selvam",
                50,
                "Male",
                "9876543212",
                "Farmer",
                "East Street"
            ),

            (
                "Kavitha",
                28,
                "Female",
                "9876543213",
                "Nurse",
                "South Street"
            ),

            (
                "Murugan",
                45,
                "Male",
                "9876543214",
                "Shopkeeper",
                "Market Road"
            )

        ]

        conn.executemany("""
            INSERT INTO villagers
            (name, age, gender, phone, occupation, address)
            VALUES (?, ?, ?, ?, ?, ?)
        """, villagers)


    # -----------------------------------------------------
    # SAMPLE SCHEMES
    # -----------------------------------------------------

    count = conn.execute(
        "SELECT COUNT(*) FROM schemes"
    ).fetchone()[0]

    if count == 0:

        schemes = [

            (
                "Education Support Scheme",
                "Financial support for eligible students.",
                "Eligible school and college students"
            ),

            (
                "Rural Housing Scheme",
                "Support for construction of houses in rural areas.",
                "Eligible rural households"
            ),

            (
                "Agriculture Support Scheme",
                "Support and assistance for farmers.",
                "Eligible farmers"
            ),

            (
                "Old Age Support Scheme",
                "Financial assistance for eligible senior citizens.",
                "Eligible senior citizens"
            )

        ]

        conn.executemany("""
            INSERT INTO schemes
            (name, description, eligibility)
            VALUES (?, ?, ?)
        """, schemes)


    # -----------------------------------------------------
    # SAMPLE PROJECTS
    # -----------------------------------------------------

    count = conn.execute(
        "SELECT COUNT(*) FROM projects"
    ).fetchone()[0]

    if count == 0:

        projects = [

            (
                "Village Road Development",
                "Construction and improvement of village roads.",
                "Main Village Road",
                "In Progress"
            ),

            (
                "Water Supply Project",
                "Improvement of drinking water facilities.",
                "Village Water Tank",
                "Planned"
            ),

            (
                "Street Light Project",
                "Installation of LED street lights.",
                "Village Streets",
                "Completed"
            ),

            (
                "Waste Management Project",
                "Improvement of village waste collection and disposal.",
                "Village Main Area",
                "Planned"
            )

        ]

        conn.executemany("""
            INSERT INTO projects
            (name, description, location, status)
            VALUES (?, ?, ?, ?)
        """, projects)


    conn.commit()

    conn.close()


# =========================================================
# START APPLICATION
# =========================================================
init_db()
add_sample_data()
if __name__ == "__main__":

    init_db()

    add_sample_data()

    print("-----------------------------------------")
    print(" 🌱 Village Development System")
    print("-----------------------------------------")
    print("Server running at:")
    print("http://127.0.0.1:5000")
    print("-----------------------------------------")

    app.run(debug=True)
