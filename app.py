import sqlite3
from datetime import datetime, time
import pandas as pd
import streamlit as st

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Teacher Dashboard | Дневник", page_icon="📚", layout="wide")

# --- DATABASE SETUP (SQLite) ---
DB_FILE = "teacher_gradebook.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            class_name TEXT NOT NULL
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            grade REAL NOT NULL,
            grade_type TEXT,
            date_added TEXT,
            FOREIGN KEY (student_id) REFERENCES students (id)
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day_of_week INTEGER NOT NULL, -- 0=Monday ... 4=Friday
            start_time TEXT NOT NULL,     -- HH:MM
            end_time TEXT NOT NULL,       -- HH:MM
            subject TEXT NOT NULL,
            class_name TEXT NOT NULL,
            room TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- HELPER FUNCTIONS ---
def get_connection():
    return sqlite3.connect(DB_FILE)

def get_grade_badge(grade: float) -> str:
    """Returns HTML for a Shkolo-style colored grade pill."""
    if grade >= 5.50:
        color = "#28a745"  # Отличен (Green)
        label = "Отличен"
    elif grade >= 4.50:
        color = "#17a2b8"  # Много добър (Blue/Cyan)
        label = "Мн. добър"
    elif grade >= 3.50:
        color = "#ffc107"  # Добър (Yellow/Amber)
        label = "Добър"
    elif grade >= 3.00:
        color = "#fd7e14"  # Среден (Orange)
        label = "Среден"
    else:
        color = "#dc3545"  # Слаб (Red)
        label = "Слаб"

    text_color = "#000000" if 3.50 <= grade < 4.50 else "#ffffff"
    return (
        f'<span title="{label}" style="background-color: {color}; color: {text_color}; '
        f'padding: 4px 10px; border-radius: 12px; font-weight: 700; font-size: 0.9rem; '
        f'display: inline-block; margin: 2px;">{grade:.2f}</span>'
    )

DAYS_BG = {
    0: "Понеделник (Monday)",
    1: "Вторник (Tuesday)",
    2: "Сряда (Wednesday)",
    3: "Четвъртък (Thursday)",
    4: "Петък (Friday)"
}

# --- SIDEBAR NAVIGATION ---
st.sidebar.title("📚 Електронен Дневник")
page = st.sidebar.radio("Навигация", ["📅 Седмична програма", "📊 Оценки и Среден успех", "⚙️ Управление (Ученици и Часове)"])

# Optional Time Override for Testing the Timetable
st.sidebar.markdown("---")
with st.sidebar.expander("🕒 Тест на часа (Debug Time)"):
    use_custom_time = st.checkbox("Използвай тестов ден/час")
    if use_custom_time:
        test_day = st.selectbox("Ден от седмицата", list(DAYS_BG.keys()), format_func=lambda x: DAYS_BG[x])
        test_time = st.time_input("Час", value=time(10, 15))
        current_weekday = test_day
        current_time = test_time
    else:
        now = datetime.now()
        current_weekday = now.weekday()
        current_time = now.time()

# ==========================================
# PAGE 1: WEEKLY TIMETABLE
# ==========================================
if page == "📅 Седмична програма":
    st.title("📅 Седмична програма (Weekly Timetable)")
    st.caption("Програмата се нулира автоматично всяка седмица. Текущият час е маркиран в зелено, а миналите часове са затъмнени.")

    conn = get_connection()
    df_tt = pd.read_sql_query("SELECT * FROM timetable ORDER BY day_of_week, start_time", conn)
    conn.close()

    if df_tt.empty:
        st.info("Все още няма добавени часове. Отидете в раздел **Управление**, за да добавите вашата програма.")
    else:
        cols = st.columns(5)
        for day_idx in range(5):
            with cols[day_idx]:
                is_today = (day_idx == current_weekday)
                header_style = "border-bottom: 3px solid #28a745; padding-bottom: 5px;" if is_today else "border-bottom: 1px solid #444; padding-bottom: 5px;"
                st.markdown(f"<h4 style='{header_style}'>{DAYS_BG[day_idx].split(' ')[0]}</h4>", unsafe_allow_html=True)

                day_lessons = df_tt[df_tt["day_of_week"] == day_idx]
                if day_lessons.empty:
                    st.caption("Няма часове")
                
                for _, row in day_lessons.iterrows():
                    s_h, s_m = map(int, row["start_time"].split(":"))
                    e_h, e_m = map(int, row["end_time"].split(":"))
                    start_t = time(s_h, s_m)
                    end_t = time(e_h, e_m)

                    # Determine lesson status relative to current week
                    if day_idx < current_weekday or (day_idx == current_weekday and current_time > end_t):
                        status = "PAST"
                    elif day_idx == current_weekday and start_t <= current_time <= end_t:
                        status = "ACTIVE"
                    else:
                        status = "UPCOMING"

                    # Card styling based on status
                    if status == "ACTIVE":
                        card_css = (
                            "background-color: rgba(40, 167, 69, 0.2); border: 2px solid #28a745; "
                            "border-radius: 8px; padding: 10px; margin-bottom: 10px;"
                        )
                        badge = '<span style="background:#28a745; color:white; padding:2px 6px; border-radius:4px; font-size:0.75rem; font-weight:bold;">СЕГА (ACTIVE)</span>'
                    elif status == "PAST":
                        card_css = (
                            "background-color: rgba(128, 128, 128, 0.1); border: 1px solid rgba(128, 128, 128, 0.2); "
                            "border-radius: 8px; padding: 10px; margin-bottom: 10px; opacity: 0.45;"
                        )
                        badge = '<span style="font-size:0.75rem; color:gray;">Минал час</span>'
                    else:
                        card_css = (
                            "background-color: rgba(255, 255, 255, 0.05); border: 1px solid rgba(128, 128, 128, 0.4); "
                            "border-radius: 8px; padding: 10px; margin-bottom: 10px;"
                        )
                        badge = ""

                    room_txt = f" | Каб. {row['room']}" if row['room'] else ""
                    st.markdown(f"""
                    <div style="{card_css}">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <small><b>{row['start_time']} - {row['end_time']}</b></small>
                            {badge}
                        </div>
                        <div style="font-size:1.05rem; font-weight:bold; margin-top:4px;">{row['subject']}</div>
                        <div style="font-size:0.85rem; opacity:0.85;">Клас: <b>{row['class_name']}</b>{room_txt}</div>
                    </div>
                    """, unsafe_allow_html=True)

# ==========================================
# PAGE 2: GRADES & AVERAGES (SHKOLO STYLE)
# ==========================================
elif page == "📊 Оценки и Среден успех":
    st.title("📊 Оценки и Среден успех")

    conn = get_connection()
    students_df = pd.read_sql_query("SELECT * FROM students ORDER BY class_name, name", conn)
    grades_df = pd.read_sql_query("SELECT * FROM grades", conn)
    conn.close()

    if students_df.empty:
        st.warning("Няма добавени ученици. Добавете ученици от меню **Управление**.")
    else:
        # Filter controls
        col1, col2 = st.columns(2)
        with col1:
            classes = ["Всички класове"] + sorted(students_df["class_name"].unique().tolist())
            selected_class = st.selectbox("Избери клас:", classes)
        with col2:
            subjects = ["Всички предмети"] + (sorted(grades_df["subject"].unique().tolist()) if not grades_df.empty else [])
            selected_subject = st.selectbox("Филтър по предмет:", subjects)

        # Quick Add Grade Form
        with st.expander("➕ Въведи нова оценка", expanded=False):
            filtered_st = students_df if selected_class == "Всички класове" else students_df[students_df["class_name"] == selected_class]
            with st.form("add_grade_form", clear_on_submit=True):
                c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
                st_choice = c1.selectbox(
                    "Ученик",
                    filtered_st["id"].tolist(),
                    format_func=lambda x: f"{filtered_st[filtered_st['id']==x]['name'].values[0]} ({filtered_st[filtered_st['id']==x]['class_name'].values[0]})"
                )
                subj_input = c2.text_input("Предмет (напр. Математика)")
                grade_val = c3.selectbox("Оценка", [6.00, 5.50, 5.00, 4.50, 4.00, 3.50, 3.00, 2.00])
                g_type = c4.selectbox("Вид", ["Текуща", "Контролно", "Класно", "Устно изпитване", "Проект"])
                
                if st.form_submit_button("Запази оценката"):
                    if subj_input.strip():
                        conn = get_connection()
                        c = conn.cursor()
                        c.execute(
                            "INSERT INTO grades (student_id, subject, grade, grade_type, date_added) VALUES (?, ?, ?, ?, ?)",
                            (st_choice, subj_input.strip(), grade_val, g_type, datetime.now().strftime("%Y-%m-%d"))
                        )
                        conn.commit()
                        conn.close()
                        st.success("Оценката е добавена успешно!")
                        st.rerun()
                    else:
                        st.error("Моля, въведете предмет.")

        st.markdown("---")

        # Build Gradebook Table
        display_students = students_df if selected_class == "Всички класове" else students_df[students_df["class_name"] == selected_class]
        
        html_rows = ""
        all_averages = []

        for _, st_row in display_students.iterrows():
            st_grades = grades_df[grades_df["student_id"] == st_row["id"]]
            if selected_subject != "Всички предмети":
                st_grades = st_grades[st_grades["subject"] == selected_subject]

            if st_grades.empty:
                badges_html = '<span style="color:gray; font-size:0.85rem;">Няма оценки</span>'
                avg_html = "-"
            else:
                badges_html = "".join([get_grade_badge(g) for g in st_grades["grade"]])
                avg_val = st_grades["grade"].mean()
                all_averages.append(avg_val)
                avg_html = get_grade_badge(avg_val)

            html_rows += f"""
            <tr style="border-bottom: 1px solid rgba(128,128,128,0.2);">
                <td style="padding: 10px;"><b>{st_row['name']}</b></td>
                <td style="padding: 10px;">{st_row['class_name']}</td>
                <td style="padding: 10px;">{badges_html}</td>
                <td style="padding: 10px; text-align: center;">{avg_html}</td>
            </tr>
            """

        if all_averages:
            overall_avg = sum(all_averages) / len(all_averages)
            st.markdown(f"**Общ среден успех за извадката:** {get_grade_badge(overall_avg)}", unsafe_allow_html=True)

        st.markdown(f"""
        <table style="width:100%; border-collapse: collapse; margin-top: 10px;">
            <thead>
                <tr style="background-color: rgba(128,128,128,0.15); text-align: left;">
                    <th style="padding: 10px;">Ученик</th>
                    <th style="padding: 10px;">Клас</th>
                    <th style="padding: 10px;">Оценки</th>
                    <th style="padding: 10px; text-align: center;">Среден успех</th>
                </tr>
            </thead>
            <tbody>
                {html_rows}
            </tbody>
        </table>
        """, unsafe_allow_html=True)

# ==========================================
# PAGE 3: MANAGEMENT (STUDENTS & TIMETABLE)
# ==========================================
elif page == "⚙️ Управление (Ученици и Часове)":
    st.title("⚙️ Управление на данните")
    tab1, tab2, tab3 = st.tabs(["👨‍🎓 Ученици", "🗓️ Добавяне в програма", "🗑️ Изтриване на записи"])

    with tab1:
        st.subheader("Добави нов ученик")
        with st.form("add_student_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            s_name = c1.text_input("Име и фамилия (напр. Иван Петров)")
            s_class = c2.text_input("Клас (напр. 9А)")
            if st.form_submit_button("Добави ученик"):
                if s_name.strip() and s_class.strip():
                    conn = get_connection()
                    c = conn.cursor()
                    c.execute("INSERT INTO students (name, class_name) VALUES (?, ?)", (s_name.strip(), s_class.strip().upper()))
                    conn.commit()
                    conn.close()
                    st.success(f"Ученикът {s_name} ({s_class.upper()}) е добавен.")
                else:
                    st.error("Попълнете всички полета.")

    with tab2:
        st.subheader("Добави час в седмичната програма")
        with st.form("add_tt_form", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            day_sel = c1.selectbox("Ден от седмицата", list(DAYS_BG.keys()), format_func=lambda x: DAYS_BG[x])
            start_t = c2.time_input("Начало на часа", value=time(8, 0))
            end_t = c3.time_input("Край на часа", value=time(8, 45))

            c4, c5, c6 = st.columns(3)
            tt_subj = c4.text_input("Предмет")
            tt_class = c5.text_input("Клас (напр. 9Б)")
            tt_room = c6.text_input("Кабинет (по желание)")

            if st.form_submit_button("Запази часа"):
                if tt_subj.strip() and tt_class.strip() and end_t > start_t:
                    conn = get_connection()
                    c = conn.cursor()
                    c.execute(
                        "INSERT INTO timetable (day_of_week, start_time, end_time, subject, class_name, room) VALUES (?, ?, ?, ?, ?, ?)",
                        (day_sel, start_t.strftime("%H:%M"), end_t.strftime("%H:%M"), tt_subj.strip(), tt_class.strip().upper(), tt_room.strip())
                    )
                    conn.commit()
                    conn.close()
                    st.success("Часът е добавен към седмичната програма!")
                else:
                    st.error("Проверете дали предметът и класът са попълнени и крайният час е след началния.")

    with tab3:
        st.subheader("Изтриване на часове или ученици")
        conn = get_connection()
        tt_all = pd.read_sql_query("SELECT * FROM timetable", conn)
        st_all = pd.read_sql_query("SELECT * FROM students", conn)
        conn.close()

        if not tt_all.empty:
            tt_to_del = st.selectbox(
                "Избери час за изтриване:",
                tt_all["id"].tolist(),
                format_func=lambda x: f"{DAYS_BG[tt_all[tt_all['id']==x]['day_of_week'].values[0]]} | {tt_all[tt_all['id']==x]['start_time'].values[0]} - {tt_all[tt_all['id']==x]['subject'].values[0]} ({tt_all[tt_all['id']==x]['class_name'].values[0]})"
            )
            if st.button("Изтрий избрания час"):
                conn = get_connection()
                conn.execute("DELETE FROM timetable WHERE id = ?", (tt_to_del,))
                conn.commit()
                conn.close()
                st.success("Часът е изтрит.")
                st.rerun()

        st.markdown("---")
        if not st_all.empty:
            st_to_del = st.selectbox(
                "Избери ученик за изтриване (изтрива и оценките му):",
                st_all["id"].tolist(),
                format_func=lambda x: f"{st_all[st_all['id']==x]['name'].values[0]} ({st_all[st_all['id']==x]['class_name'].values[0]})"
            )
            if st.button("Изтрий ученика"):
                conn = get_connection()
                conn.execute("DELETE FROM grades WHERE student_id = ?", (st_to_del,))
                conn.execute("DELETE FROM students WHERE id = ?", (st_to_del,))
                conn.commit()
                conn.close()
                st.success("Ученикът е изтрит.")
                st.rerun()
