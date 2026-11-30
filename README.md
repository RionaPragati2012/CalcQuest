# 🦊 CalcQuest
> **"Level Up Your Math Skills, One Quest at a Time!"**

**CalcQuest** is a 100% free, interactive Python web application designed for **Ontario Grade 1–8 students**. Aligned with the Ontario Mathematics Curriculum, CalcQuest turns math practice into a personalized adventure guided by **Pip the Fox**, complete with animated lessons, bite-sized micro-worksheets, EQAO prep quests, and a grade-adaptive AI tutor.

---

## ✨ Key Features

- **Grade-Adaptive Experience (Grades 1–8):** Automatically tailors language, visuals, and difficulty to the student's grade level.
- **3-Level Progressive Learning Flow:**
  1. **Home:** Clean chapter overview (+ dedicated **EQAO Prep Quest** modules for **Grades 3 & 6**).
  2. **Chapter View:** Bite-sized parts breaking down each math strand.
  3. **Part Workspace:** 1 interactive animated lesson with voice narration followed by progressive **Micro-Worksheets** and a Mastery Mini-Quiz.
- **AI Tutor & "Explain My Mistake" (Powered by Gemini):** Instead of just marking answers wrong, Pip gently explains *why* a mistake happened and gives grade-appropriate hints.
- **Effort-Based Gamification:**
  - Earn **Participation XP** for watching lessons, completing micro-worksheets, and fixing mistakes.
  - **Adaptive Weekly Stretch Goals:** Automatically sets a slightly higher XP target (+15%) each week with a **+50 Bonus XP** reward.
  - **Pip's Costume Closet:** Unlock and equip fun costumes for Pip across all grades.
  - **Grade 3–8 Weekly Leaderboard:** Friendly weekly competition starting at Grade 3 (while Grades 1–2 focus on personal star milestones).

---

## 🛠️ Tech Stack (100% Free Tier)

- **Backend:** Python, Flask
- **Frontend:** HTML5, Tailwind CSS, Vanilla JavaScript, Built-in SVG Mascot & Web Speech Narration
- **AI Engine:** Google Gemini API (`google-genai`)
- **Database & Hosting:** Supabase (PostgreSQL) & Render

---

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd calcquest
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Create a `.env` file in the root folder and add your free API key from Google AI Studio:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   FLASK_SECRET_KEY=calcquest_secret_key
   ```

4. **Run the app:**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser!

---

## 🎓 Community Impact

Built by an Ontario high school student as a free, accessible math and EQAO preparation tool for Grade 1–8 students across Ontario.
