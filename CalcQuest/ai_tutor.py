import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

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

def ask_pip_tutor(grade: int, student_question: str, current_topic: str = "Math") -> str:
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
        return "Pip's AI radio is connecting! Make sure GEMINI_API_KEY is added in Render Environment Variables."

def explain_my_mistake(grade: int, question: str, wrong_answer: str, correct_answer: str) -> str:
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
        return "Pip couldn't reach his AI notebook right now—double-check each step and try again!"
