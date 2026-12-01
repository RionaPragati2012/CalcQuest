import os
import math
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from dotenv import load_dotenv
from ai_tutor import ask_pip_tutor, explain_my_mistake
from curriculum import CURRICULUM

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "Templates") if os.path.exists(os.path.join(BASE_DIR, "Templates")) else os.path.join(BASE_DIR, "..", "Templates")
STATIC_DIR = os.path.join(BASE_DIR, "Static") if os.path.exists(os.path.join(BASE_DIR, "Static")) else os.path.join(BASE_DIR, "..", "Static")

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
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

USERS = {}

def get_default_chapters(grade: int):
    return CURRICULUM.get(grade, CURRICULUM[1])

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

    chapters = get_default_chapters(user["grade"])
    grade_leaderboard = sorted(
        [u for u in USERS.values() if u["grade"] == user["grade"]],
        key=lambda x: x["weekly_xp"],
        reverse=True,
    )
    return render_template(
        "dashboard.html",
        user=user,
        chapters=chapters,
        costumes=COSTUMES,
        leaderboard=grade_leaderboard,
    )

@app.route("/chapter/<chapter_id>")
def view_chapter(chapter_id):
    user = USERS.get(session.get("user_email"))
    if not user:
        return redirect(url_for("login"))

    chapters = get_default_chapters(user["grade"])
    chapter = next((c for c in chapters if c["id"] == chapter_id), None)
    return render_template("chapter.html", user=user, chapter=chapter)

@app.route("/part/<chapter_id>/<part_id>")
def view_part(chapter_id, part_id):
    user = USERS.get(session.get("user_email"))
    if not user:
        return redirect(url_for("login"))

    chapters = get_default_chapters(user["grade"])
    chapter = next((c for c in chapters if c["id"] == chapter_id), None)
    part = next((p for p in chapter["parts"] if p["id"] == part_id), None) if chapter else None
    return render_template("part.html", user=user, chapter=chapter, part=part)

@app.route("/api/award_xp", methods=["POST"])
def api_award_xp():
    user = USERS.get(session.get("user_email"))
    if not user:
        return jsonify({"error": "Not logged in"}), 401

    data = request.json
    xp = int(data.get("xp", 15))
    activity_id = data.get("activity_id")

    if activity_id and activity_id not in user["completed_activities"]:
        user["completed_activities"].append(activity_id)

    user["weekly_xp"] += xp
    user["total_xp"] += xp
    user["next_week_goal"] = calculate_next_goal(user["weekly_xp"])

    bonus_unlocked = False
    if not user["goal_bonus_claimed"] and user["weekly_xp"] >= user["weekly_goal"]:
        user["goal_bonus_claimed"] = True
        user["total_xp"] += XP_REWARDS["weekly_goal_bonus"]
        bonus_unlocked = True

    return jsonify({
        "total_xp": user["total_xp"],
        "weekly_xp": user["weekly_xp"],
        "weekly_goal": user["weekly_goal"],
        "bonus_unlocked": bonus_unlocked,
    })

@app.route("/api/equip_costume", methods=["POST"])
def api_equip_costume():
    user = USERS.get(session.get("user_email"))
    if not user:
        return jsonify({"error": "Not logged in"}), 401
    user["equipped_costume"] = request.json.get("costume_id", "scarf")
    return jsonify({"equipped": user["equipped_costume"]})

@app.route("/api/ai_tutor", methods=["POST"])
def api_ai_tutor():
    user = USERS.get(session.get("user_email"))
    grade = user["grade"] if user else 3
    data = request.json
    reply = ask_pip_tutor(grade, data.get("question", ""), data.get("topic", "Math"))
    return jsonify({"reply": reply})

@app.route("/api/explain_mistake", methods=["POST"])
def api_explain_mistake():
    user = USERS.get(session.get("user_email"))
    grade = user["grade"] if user else 3
    if user:
        user["mistakes_fixed"] += 1
    data = request.json
    explanation = explain_my_mistake(
        grade,
        data.get("question", ""),
        data.get("wrong_answer", ""),
        data.get("correct_answer", ""),
    )
    return jsonify({"explanation": explanation})

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
