import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY", "")
HAS_REAL_KEY = bool(API_KEY and API_KEY != "pending_key")
client = genai.Client(api_key=API_KEY) if HAS_REAL_KEY else None

def get_grade_persona(grade: int) -> str:
    if grade <= 2:
        return (
            f"You are Explorer Pip, a cheerful orange fox wearing a red scarf, helping a Grade {grade} student (age 6-7). "
            "Use very simple words, short 1-sentence steps, friendly emojis, and concrete examples like apples, toys, or blocks."
        )
    elif grade <= 5:
        return (
            f"You are Ranger Pip, an adventurous fox wearing explorer goggles, helping a Grade {grade} student (age 8-10). "
            "Use encouraging, clear language with step-by-step hints and relatable real-world examples."
        )
    else:
        return (
            f"You are Tech Pip, a clever study-partner fox wearing headphones and a holo-visor, helping a Grade {grade} student (age 11-13). "
            "Keep your tone respectful, concise, and clear—never babyish—focusing on algebraic reasoning and problem-solving steps."
        )

def smart_fallback_tutor(grade: int, question: str, topic: str) -> str:
    if grade <= 2:
        return (
            f"🦊 Explorer Pip says: Great question about {topic}! "
            "Try counting on your fingers or drawing little stars for each number, then check your count one more time! ⭐"
        )
    elif grade <= 5:
        return (
            f"🦊 Ranger Pip says: Good thinking! For {topic}, break the problem into two smaller steps: "
            "first underline the numbers you need, then check whether you are putting groups together (+ / ×) or taking away (- / ÷)."
        )
    else:
        return (
            f"🦊 Tech Pip says: Let's break down this {topic} problem step by step: "
            "1) Identify what variable or value you're solving for, 2) Write down the formula or operation first, and 3) Double-check your signs and units."
        )

def smart_fallback_mistake(grade: int, question: str, wrong_answer: str, correct_answer: str) -> str:
    if grade <= 2:
        return (
            f"Nice try putting {wrong_answer}! 🦊 Look closely at the numbers again—count forward or backward one step at a time from the starting number and give it another try!"
        )
    elif grade <= 5:
        return (
            f"Good effort with {wrong_answer}! 🦊 Double-check your place value (ones, tens, hundreds) and re-read the question carefully to make sure you didn't miss a step."
        )
    else:
        return (
            f"Close try with {wrong_answer}! 🦊 Check your order of operations (BEDMAS), signs, and rounding—walk through each line of your calculation to spot where it shifted."
        )

def ask_pip_tutor(grade: int, student_question: str, current_topic: str = "Math") -> str:
    if not HAS_REAL_KEY:
        return smart_fallback_tutor(grade, student_question, current_topic)

    persona = get_grade_persona(grade)
    prompt = (
        f"{persona}\n"
        f"The student is currently working on: {current_topic} (Ontario Math Curriculum).\n"
        f"Student's question: {student_question}\n"
        "Give a helpful, encouraging answer tailored strictly to their grade level. Keep it concise (3-5 short sentences max)."
    )
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text
    except Exception:
        return smart_fallback_tutor(grade, student_question, current_topic)

def explain_my_mistake(grade: int, question: str, wrong_answer: str, correct_answer: str) -> str:
    if not HAS_REAL_KEY:
        return smart_fallback_mistake(grade, question, wrong_answer, correct_answer)

    persona = get_grade_persona(grade)
    prompt = (
        f"{persona}\n"
        f"A Grade {grade} student answered a math problem incorrectly.\n"
        f"Problem: {question}\n"
        f"Student's Wrong Answer: {wrong_answer}\n"
        f"Correct Answer: {correct_answer}\n"
        "1. Praise their effort for trying.\n"
        "2. Gently point out the specific step or thinking error that led to their wrong answer.\n"
        "3. Give a clear hint so they can solve it on their retry (do NOT just dump the answer without explaining why)."
    )
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text
    except Exception:
        return smart_fallback_mistake(grade, question, wrong_answer, correct_answer)
