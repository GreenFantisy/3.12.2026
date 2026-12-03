from datetime import date
import os
import pandas as pd
import streamlit as st
from google import genai

st.set_page_config(
    page_title="ШКОЛО | Електронен дневник",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- WHITE SHKOLO-INSPIRED THEME ---
st.markdown(
    """
    <style>
        .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background-color: #ffffff !important;
            color: #1e293b !important;
        }
        .block-container {
            background-color: #ffffff !important;
            padding-top: 1.25rem;
        }
        [data-testid="stSidebar"] {
            background-color: #2b4c7e !important;
        }
        [data-testid="stSidebar"] * {
            color: #ffffff !important;
        }
        .shkolo-topbar {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-left: 4px solid #2b4c7e;
            color: #1e293b;
            padding: 10px 16px;
            border-radius: 6px;
            margin-bottom: 14px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-weight: 600;
        }
        .kpi-card {
            border-radius: 6px;
            padding: 14px 16px;
            color: #ffffff !important;
            margin-bottom: 12px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.06);
        }
        .kpi-value {
            font-size: 28px;
            font-weight: 700;
            line-height: 1.1;
            color: #ffffff !important;
        }
        .kpi-label {
            font-size: 13px;
            margin-top: 4px;
            color: #ffffff !important;
        }
        .panel-box {
            background-color: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 6px;
            padding: 14px 16px;
            margin-bottom: 14px;
        }
        .panel-title {
            font-size: 12px;
            font-weight: 700;
            letter-spacing: 0.4px;
            color: #334155;
            text-transform: uppercase;
            margin-bottom: 10px;
        }
        .grade-badge {
            display: inline-block;
            padding: 3px 9px;
            margin-right: 4px;
            border-radius: 4px;
            font-weight: 700;
            font-size: 13px;
            color: #ffffff;
        }
        .g-6 { background-color: #2e7d32; }
        .g-5 { background-color: #0288d1; }
        .g-4 { background-color: #f9a825; color: #1e293b; }
        .g-3 { background-color: #ef6c00; }
        .g-2 { background-color: #c62828; }
    </style>
    """,
    unsafe_allow_html=True,
)

STUDENTS = ["Иван Петров", "Мария Георгиева", "Елена Николова"]
SUBJECTS = ["Математика", "Български език", "Информатика", "История", "Английски език"]

# --- INITIALIZE SESSION STATE ---
if "grades_df" not in st.session_state:
    st.session_state.grades_df = pd.DataFrame([
        {"Ученик": "Иван Петров", "Предмет": "Математика", "Оценка": 6, "Вид": "Текуща", "Дата": "2026-11-10"},
        {"Ученик": "Иван Петров", "Предмет": "Математика", "Оценка": 5, "Вид": "Контролно", "Дата": "2026-11-24"},
        {"Ученик": "Иван Петров", "Предмет": "Български език", "Оценка": 5, "Вид": "Текуща", "Дата": "2026-11-12"},
        {"Ученик": "Иван Петров", "Предмет": "Информатика", "Оценка": 6, "Вид": "Проект", "Дата": "2026-11-18"},
        {"Ученик": "Мария Георгиева", "Предмет": "Математика", "Оценка": 6, "Вид": "Контролно", "Дата": "2026-11-24"},
        {"Ученик": "Мария Георгиева", "Предмет": "История", "Оценка": 5, "Вид": "Изпитване", "Дата": "2026-11-20"},
        {"Ученик": "Елена Николова", "Предмет": "Английски език", "Оценка": 6, "Вид": "Текуща", "Дата": "2026-11-22"},
    ])

if "absences_df" not in st.session_state:
    st.session_state.absences_df = pd.DataFrame([
        {"Ученик": "Иван Петров", "Предмет": "История", "Тип": "Неизвинено", "Часове": 1.0, "Дата": "2026-11-19"},
        {"Ученик": "Мария Георгиева", "Предмет": "Математика", "Тип": "Закъснение", "Часове": 0.5, "Дата": "2026-11-25"},
        {"Ученик": "Елена Николова", "Предмет": "Български език", "Тип": "Извинено", "Часове": 1.0, "Дата": "2026-11-26"},
    ])

if "remarks_df" not in st.session_state:
    st.session_state.remarks_df = pd.DataFrame([
        {"Ученик": "Иван Петров", "Тип": "Похвала", "Текст": "Отлично представяне по информатика.", "Учител": "Г-н Димитров", "Дата": "2026-11-16"},
        {"Ученик": "Иван Петров", "Тип": "Забележка", "Текст": "Липсващо домашно по история.", "Учител": "Г-жа Стоянова", "Дата": "2026-11-19"},
        {"Ученик": "Мария Георгиева", "Тип": "Похвала", "Текст": "Активно участие в час по математика.", "Учител": "Г-н Димитров", "Дата": "2026-11-24"},
    ])

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": "Здравей! Аз съм AI асистентът в Школо. Мога да ти обобщя оценките, отсъствията и отзивите на избрания ученик или да дам съвет за подобряване на успеха.",
        }
    ]


def render_badges(values):
    return "".join(f'<span class="grade-badge g-{int(v)}">{int(v)}</span>' for v in values)


def build_student_context(student: str, grades_df: pd.DataFrame, abs_df: pd.DataFrame, rem_df: pd.DataFrame) -> str:
    sg = grades_df[grades_df["Ученик"] == student]
    sa = abs_df[abs_df["Ученик"] == student]
    sr = rem_df[rem_df["Ученик"] == student]
    avg = f"{sg['Оценка'].mean():.2f}" if not sg.empty else "няма оценки"
    return (
        f"Ученик: {student}\n"
        f"Среден успех: {avg}\n"
        f"Оценки:\n{sg.to_string(index=False) if not sg.empty else 'Няма'}\n\n"
        f"Отсъствия:\n{sa.to_string(index=False) if not sa.empty else 'Няма'}\n\n"
        f"Отзиви:\n{sr.to_string(index=False) if not sr.empty else 'Няма'}"
    )


def ask_ai_chatbot(prompt: str, history: list, context: str, role_label: str, api_key: str) -> str:
    resolved_key = api_key.strip() or os.getenv("GEMINI_API_KEY", "").strip()
    if resolved_key:
        client = genai.Client(api_key=resolved_key)
        formatted_history = "\n".join(
            f"{'Потребител' if m['role'] == 'user' else 'Асистент'}: {m['content']}"
            for m in history[-6:]
        )
        full_prompt = (
            "Ти си полезен AI асистент в българския електронен дневник Школо (скала 2-6).\n"
            f"Текуща роля на потребителя: {role_label}.\n"
            "Използвай предоставените данни за ученика като основен източник на факти и отговаряй ясно и конкретно.\n\n"
            f"--- ДАННИ ЗА УЧЕНИКА ---\n{context}\n\n"
            f"--- ПРЕДХОДЕН РАЗГОВОР ---\n{formatted_history}\n\n"
            f"--- НОВ ВЪПРОС ---\n{prompt}"
        )
        res = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=full_prompt,
        )
        return res.text or "Не успях да генерирам отговор."

    q = prompt.lower()
    if any(w in q for w in ["успех", "среден", "оценк", "grade", "average"]):
        return f"По текущите данни:\n\n```\n{context.split('Отсъствия:')[0].strip()}\n```"
    if any(w in q for w in ["отсъств", "неизвинен", "закъсн", "absence"]):
        abs_part = context.split("Отсъствия:")[1].split("Отзиви:")[0].strip()
        return f"Отсъствия за ученика:\n\n```\n{abs_part}\n```"
    if any(w in q for w in ["отзив", "похвал", "забележ"]):
        rem_part = context.split("Отзиви:")[1].strip()
        return f"Отзиви за ученика:\n\n```\n{rem_part}\n```"
    return (
        "Няма въведен `GEMINI_API_KEY`. Можеш да въведеш ключ в страничната лента за пълни AI отговори, "
        "или да попиташ директно за **среден успех / оценки**, **отсъствия** или **отзиви**."
    )


# --- SIDEBAR ---
st.sidebar.markdown("### 📘 ШКОЛО")
role = st.sidebar.radio("Роля:", ["Ученик", "Учител"])
selected_student = st.sidebar.selectbox("Избран ученик:", STUDENTS)
nav = st.sidebar.radio(
    "Раздел:",
    ["Общ преглед", "Оценки", "Отсъствия", "Отзиви", "AI Чатбот"],
)
st.sidebar.markdown("---")
gemini_api_key = st.sidebar.text_input("Gemini API Key", type="password", help="По избор; използва GEMINI_API_KEY от средата, ако е наличен.")
st.sidebar.caption("Пловдив • 10 А клас • 2026/2027")

# --- TOP HEADER ---
role_badge = "Режим: УЧИТЕЛ (редакция разрешена)" if role == "Учител" else "Режим: УЧЕНИК (само преглед)"
st.markdown(
    f'<div class="shkolo-topbar"><span>ШКОЛО — {selected_student}</span><span>{role_badge}</span></div>',
    unsafe_allow_html=True,
)

# --- STUDENT STATS ---
s_grades = st.session_state.grades_df[st.session_state.grades_df["Ученик"] == selected_student]
s_abs = st.session_state.absences_df[st.session_state.absences_df["Ученик"] == selected_student]
s_rem = st.session_state.remarks_df[st.session_state.remarks_df["Ученик"] == selected_student]

avg_grade = s_grades["Оценка"].mean() if not s_grades.empty else 0.0
unexcused_hours = s_abs[s_abs["Тип"] == "Неизвинено"]["Часове"].sum() if not s_abs.empty else 0.0
excused_hours = s_abs[s_abs["Тип"] == "Извинено"]["Часове"].sum() if not s_abs.empty else 0.0
late_hours = s_abs[s_abs["Тип"] == "Закъснение"]["Часове"].sum() if not s_abs.empty else 0.0
praise_count = len(s_rem)
