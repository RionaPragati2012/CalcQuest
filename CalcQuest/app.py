import os
import math
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from dotenv import load_dotenv
from ai_tutor import ask_pip_tutor, explain_my_mistake

load_dotenv()

app = Flask(__name__, template_folder="../Templates", static_folder="../Static")
app.secret_key = os.getenv("FLASK_SECRET_KEY", "calcquest_dev_key")

XP_REWARDS = {
    "watch_video": 15,
    "worksheet": 20,
    "quiz": 30,
    "mistake_retry": 20,
    "weekly_goal_bonus": 50,
}

COSTUMES = [
    {"id": "scarf", "name": "Red Explorer Scarf", "xp": 0, "icon": "🧣"},
    {"id": "goggles", "name": "Adventure Goggles", "xp": 80, "icon": "🥽"},
    {"id": "wizard", "name": "Math Wizard Hat", "xp": 180, "icon": "🧙‍♂️"},
    {"id": "cape", "name": "Super Fox Cape", "xp": 300, "icon": "🦸"},
    {"id": "visor", "name": "Cyber Holo-Visor", "xp": 450, "icon": "🕶️"},
    {"id": "crown", "name": "Grandmaster Crown", "xp": 700, "icon": "👑"},
]

CURRICULUM = {
    1: [
        {
            "id": "g1_c1",
            "title": "Chapter 1: Counting & Numbers to 50",
            "is_eqao": False,
            "parts": [
                {
                    "id": "g1_c1_p1",
                    "title": "Part 1: Counting Forward & Backward to 50",
                    "video_slides": [
                        "Hi! I'm Explorer Pip! Today we're counting acorns up to 50!",
                        "When we count from 1 to 10, each number adds 1 more acorn: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10!",
                        "After 10 come the teen numbers (11 to 20), and then groups of ten: 20, 30, 40, 50!"
                    ],
                    "activities": [
                        {
                            "id": "w1",
                            "type": "Worksheet",
                            "label": "Level 1: Counting 1 to 10",
                            "xp": 15,
                            "questions": [
                                {"q": "What number comes right after 7?", "a": "8"},
                                {"q": "Count the stars: ⭐ ⭐ ⭐ ⭐ ⭐. How many?", "a": "5"},
                            ]
                        },
                        {
                            "id": "w2",
                            "type": "Worksheet",
                            "label": "Level 2: Counting 11 to 20",
                            "xp": 20,
                            "questions": [
                                {"q": "What number comes between 14 and 16?", "a": "15"},
                                {"q": "Count backward: 20, 19, 18, ___", "a": "17"},
                            ]
                        },
                        {
                            "id": "w3",
                            "type": "Worksheet",
                            "label": "Level 3: Counting 21 to 50",
                            "xp": 25,
                            "questions": [
                                {"q": "What number comes right after 39?", "a": "40"},
                                {"q": "Fill in the missing number: 47, 48, ___, 50", "a": "49"},
                            ]
                        },
                        {
                            "id": "q1",
                            "type": "Quiz",
                            "label": "Part 1 Mastery Mini-Quiz",
                            "xp": 30,
                            "questions": [
                                {"q": "Which number is bigger: 28 or 42?", "a": "42"},
                                {"q": "What is 1 less than 30?", "a": "29"},
                            ]
                        }
                    ]
                }
            ]
        },
        {"id": "g1_c2", "title": "Chapter 2: Addition & Subtraction Adventures", "is_eqao": False, "parts": []},
        {"id": "g1_c3", "title": "Chapter 3: Patterns & Secret Rules", "is_eqao": False, "parts": []},
        {"id": "g1_c4", "title": "Chapter 4: Shapes, Measurement & Time", "is_eqao": False, "parts": []},
        {"id": "g1_c5", "title": "Chapter 5: Data & Canadian Coins", "is_eqao": False, "parts": []},
    ],
    3: [
        {
            "id": "g3_c1",
            "title": "Chapter 1: Numbers to 1,000 & Fractions",
            "is_eqao": False,
            "parts": [
                {
                    "id": "g3_c1_p1",
                    "title": "Part 1: Place Value & Rounding to 1,000",
                    "video_slides": [
                        "Welcome Ranger! Let's break down 3-digit numbers into Hundreds, Tens, and Ones.",
                        "In the number 472, the 4 means 400, the 7 means 70, and the 2 means 2 ones!",
                        "To round to the nearest ten, look at the ones digit: 5 or more rounds UP, 4 or less rounds DOWN."
                    ],
                    "activities": [
                        {
                            "id": "w1",
                            "type": "Worksheet",
                            "label": "Level 1: Hundreds, Tens & Ones",
                            "xp": 15,
                            "questions": [
                                {"q": "What is the value of the digit 6 in 645?", "a": "600"},
                                {"q": "Write 300 + 40 + 9 as one number.", "a": "349"},
                            ]
                        },
                        {
                            "id": "q1",
                            "type": "Quiz",
                            "label": "Part 1 Mastery Mini-Quiz",
                            "xp": 30,
                            "questions": [
                                {"q": "Round 268 to the nearest ten.", "a": "270"},
                            ]
                        }
                    ]
                }
            ]
        },
        {"id": "g3_c2", "title": "Chapter 2: Multi-Digit Operations & Multiplication", "is_eqao": False, "parts": []},
        {"id": "g3_c3", "title": "Chapter 3: Algebra & Grid Coding", "is_eqao": False, "parts": []},
        {"id": "g3_c4", "title": "Chapter 4: Area, Perimeter & Mass", "is_eqao": False, "parts": []},
        {"id": "g3_c5", "title": "Chapter 5: Data Literacy & Financial Decisions", "is_eqao": False, "parts": []},
        {
            "id": "g3_eqao",
            "title": "EQAO Prep Quest: Grade 3 Provincial Mission",
            "is_eqao": True,
            "parts": [
                {
                    "id": "g3_eqao_p1",
                    "title": "EQAO Part 1: Multi-Step Word Problems",
                    "video_slides": [
                        "Ready for the Grade 3 EQAO Quest? Read every word problem twice and underline the numbers!",
                        "Break big questions into two small steps so you never get tricked."
                    ],
                    "activities": [
                        {
                            "id": "eqao_w1",
                            "type": "EQAO Practice",
                            "label": "EQAO Warm-Up Challenge",
                            "xp": 35,
                            "questions": [
                                {"q": "Sam has 3 packs of 6 stickers. He gives 4 stickers to a friend. How many stickers are left?", "a": "14"},
                            ]
                        }
                    ]
                }
            ]
        }
    ]
}

USERS = {}

def get_default_chapters(grade: int):
    if grade in CURRICULUM:
        return CURRICULUM[grade]
    base = [
        {"id": f"g{grade}_c1", "title": f"Chapter 1: Number Sense & Operations (Grade {grade})", "is_eqao": False, "parts": []},
        {"id": f"g{grade}_c2", "title": f"Chapter 2: Fractions, Decimals & Percents (Grade {grade})", "is_eqao": False, "parts": []},
        {"id": f"g{grade}_c3", "title": f"Chapter 3: Algebra & Coding Patterns (Grade {grade})", "is_eqao": False, "parts": []},
        {"id": f"g{grade}_c4", "title": f"Chapter 4: Spatial Sense & Geometry (Grade {grade})", "is_eqao": False, "parts": []},
        {"id": f"g{grade}_c5", "title": f"Chapter 5: Data & Financial Literacy (Grade {grade})", "is_eqao": False, "parts": []},
    ]
    if grade == 6:
        base.append({"id": "g6_eqao", "title": "EQAO Prep Quest: Grade 6 Provincial Mission", "is_eqao": True, "parts": []})
    return base

def calculate_next_goal(last_week_xp: int) -> int:
    if last_week_xp < 50:
        return 75
    return min(math.ceil((last_week_xp * 1.15) / 10) * 10, last_week_xp + 100)

@app.route("/manifest.json")
def manifest():
    return app.send_static_file("manifest.json")

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        pin = request.form["pin"].strip()
        first_name = request.form["first_name"].strip()
        birth_year = int(request.form["birth_year"])
        grade = int(request.form["grade"])

        if email not in USERS:
            USERS[email] = {
                "first_name": first_name,
                "nickname": f"{first_name}Fox{grade}",
                "email": email,
                "pin": pin,
                "birth_year": birth_year,
                "grade": grade,
                "total_xp": 0,
                "last_week_xp": 60,
                "weekly_xp": 0,
                "weekly_goal": 75,
                "next_week_goal": 90,
                "goal_bonus_claimed": False,
                "equipped_costume": "scarf",
                "completed_activities": [],
                "mistakes_fixed": 0,
            }
        elif USERS[email]["pin"] != pin:
            return render_template("login.html", error="Incorrect 4-digit PIN. Try again!")

        session["user_email"] = email
        return redirect(url_for("dashboard"))

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    user = USERS.get(session.get("user_email"))
    if not user:
        return redirect(url_for("login"))
