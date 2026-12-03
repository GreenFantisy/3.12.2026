from datetime import date
import pandas as pd
import streamlit as st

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


def render_badges(values):
    return "".join(f'<span class="grade-badge g-{int(v)}">{int(v)}</span>' for v in values)


# --- SIDEBAR: ROLE & STUDENT SWITCHER ---
st.sidebar.markdown("### 📘 ШКОЛО")
role = st.sidebar.radio("Роля:", ["Ученик", "Учител"])
selected_student = st.sidebar.selectbox("Избран ученик:", STUDENTS)
nav = st.sidebar.radio(
    "Раздел:",
    ["Общ преглед", "Оценки", "Отсъствия", "Отзиви"],
)
st.sidebar.markdown("---")
st.sidebar.caption("Пловдив • 10 А клас • 2026/2027")

# --- TOP HEADER ---
role_badge = "Режим: УЧИТЕЛ (редакция разрешена)" if role == "Учител" else "Режим: УЧЕНИК (само преглед)"
st.markdown(
    f'<div class="shkolo-topbar"><span>ШКОЛО — {selected_student}</span><span>{role_badge}</span></div>',
    unsafe_allow_html=True,
)

# --- STUDENT STATS CALCULATION ---
s_grades = st.session_state.grades_df[st.session_state.grades_df["Ученик"] == selected_student]
s_abs = st.session_state.absences_df[st.session_state.absences_df["Ученик"] == selected_student]
s_rem = st.session_state.remarks_df[st.session_state.remarks_df["Ученик"] == selected_student]

avg_grade = s_grades["Оценка"].mean() if not s_grades.empty else 0.0
unexcused_hours = s_abs[s_abs["Тип"] == "Неизвинено"]["Часове"].sum() if not s_abs.empty else 0.0
excused_hours = s_abs[s_abs["Тип"] == "Извинено"]["Часове"].sum() if not s_abs.empty else 0.0
late_hours = s_abs[s_abs["Тип"] == "Закъснение"]["Часове"].sum() if not s_abs.empty else 0.0
praise_count = len(s_rem[s_rem["Тип"] == "Похвала"])
remark_count = len(s_rem[s_rem["Тип"] == "Забележка"])

# --- KPI ROW FOR SELECTED STUDENT ---
kpis = [
    (f"{avg_grade:.2f}", "Среден успех", "#2196f3"),
    (f"{len(s_grades)}", "Брой оценки", "#00acc1"),
    (f"{unexcused_hours:.1f}", "Неизвинени ч.", "#e53935"),
    (f"{excused_hours:.1f}", "Извинени ч.", "#2e7d32"),
    (f"{late_hours:.1f}", "Закъснения ч.", "#fbc02d"),
    (f"{praise_count} / {remark_count}", "Похвали / Забележки", "#8e24aa"),
]

kpi_cols = st.columns(6)
for col, (val, label, color) in zip(kpi_cols, kpis):
    with col:
        st.markdown(
            f'<div class="kpi-card" style="background-color:{color};"><div class="kpi-value">{val}</div><div class="kpi-label">{label}</div></div>',
            unsafe_allow_html=True,
        )

# --- SECTION 1: ОБЩ ПРЕГЛЕД ---
if nav == "Общ преглед":
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="panel-box"><div class="panel-title">Успех по предмети</div>', unsafe_allow_html=True)
        if not s_grades.empty:
            subj_means = s_grades.groupby("Предмет")["Оценка"].mean().round(2)
            st.bar_chart(subj_means, height=220)
        else:
            st.write("Няма въведени оценки.")
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="panel-box"><div class="panel-title">Часове отсъствия по тип</div>', unsafe_allow_html=True)
        if not s_abs.empty:
            abs_by_type = s_abs.groupby("Тип")["Часове"].sum()
            st.bar_chart(abs_by_type, height=220)
        else:
            st.write("Няма регистрирани отсъствия.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="panel-box"><div class="panel-title">Текущи оценки по предмети</div>', unsafe_allow_html=True)
    for subj in SUBJECTS:
        vals = s_grades[s_grades["Предмет"] == subj]["Оценка"].tolist()
        r1, r2, r3 = st.columns([2, 4, 1])
        r1.write(f"**{subj}**")
        if vals:
            r2.markdown(render_badges(vals), unsafe_allow_html=True)
            r3.write(f"**{sum(vals)/len(vals):.2f}**")
        else:
            r2.caption("Няма оценки")
            r3.write("—")
    st.markdown("</div>", unsafe_allow_html=True)

# --- SECTION 2: ОЦЕНКИ ---
elif nav == "Оценки":
    if role == "Учител":
        st.markdown('<div class="panel-box"><div class="panel-title">Добави нова оценка на ученик</div>', unsafe_allow_html=True)
        with st.form("add_grade", clear_on_submit=True):
            f1, f2, f3, f4, f5 = st.columns(5)
            g_student = f1.selectbox("Ученик", STUDENTS, index=STUDENTS.index(selected_student))
            g_subj = f2.selectbox("Предмет", SUBJECTS)
            g_val = f3.selectbox("Оценка", [6, 5, 4, 3, 2])
            g_kind = f4.selectbox("Вид", ["Текуща", "Контролно", "Класно", "Проект", "Изпитване"])
            g_date = f5.date_input("Дата", date.today())
            if st.form_submit_button("Запази оценка"):
                new_row = pd.DataFrame([{
                    "Ученик": g_student,
                    "Предмет": g_subj,
                    "Оценка": int(g_val),
                    "Вид": g_kind,
                    "Дата": str(g_date),
                }])
                st.session_state.grades_df = pd.concat([st.session_state.grades_df, new_row], ignore_index=True)
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="panel-box"><div class="panel-title">Редактирай или изтрий оценки (двоен клик върху клетка или избор на ред за изтриване)</div>', unsafe_allow_html=True)
        student_mask = st.session_state.grades_df["Ученик"] == selected_student
        edited_grades = st.data_editor(
            st.session_state.grades_df[student_mask],
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "Ученик": st.column_config.SelectboxColumn("Ученик", options=STUDENTS, required=True),
                "Предмет": st.column_config.SelectboxColumn("Предмет", options=SUBJECTS, required=True),
                "Оценка": st.column_config.SelectboxColumn("Оценка", options=[6, 5, 4, 3, 2], required=True),
                "Вид": st.column_config.SelectboxColumn("Вид", options=["Текуща", "Контролно", "Класно", "Проект", "Изпитване"], required=True),
                "Дата": st.column_config.TextColumn("Дата", required=True),
            },
            key=f"editor_grades_{selected_student}",
        )
        if st.button("Запази промените в оценките"):
            other_rows = st.session_state.grades_df[~student_mask]
            edited_grades["Ученик"] = selected_student
            st.session_state.grades_df = pd.concat([other_rows, edited_grades], ignore_index=True)
            st.success("Оценките са актуализирани.")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown('<div class="panel-box"><div class="panel-title">Оценки на ученика</div>', unsafe_allow_html=True)
        st.dataframe(s_grades, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

# --- SECTION 3: ОТСЪСТВИЯ ---
elif nav == "Отсъствия":
    if role == "Учител":
        st.markdown('<div class="panel-box"><div class="panel-title">Добави отсъствие или закъснение</div>', unsafe_allow_html=True)
        with st.form("add_abs", clear_on_submit=True):
            a1, a2, a3, a4, a5 = st.columns(5)
            a_student = a1.selectbox("Ученик", STUDENTS, index=STUDENTS.index(selected_student))
            a_subj = a2.selectbox("Предмет", SUBJECTS)
            a_type = a3.selectbox("Тип", ["Неизвинено", "Извинено", "Закъснение"])
            a_hours = a4.number_input("Часове", min_value=0.5, max_value=8.0, value=0.5 if a_type == "Закъснение" else 1.0, step=0.5)
            a_date = a5.date_input("Дата", date.today())
            if st.form_submit_button("Добави отсъствие"):
                new_abs = pd.DataFrame([{
                    "Ученик": a_student,
                    "Предмет": a_subj,
                    "Тип": a_type,
                    "Часове": float(a_hours),
                    "Дата": str(a_date),
                }])
                st.session_state.absences_df = pd.concat([st.session_state.absences_df, new_abs], ignore_index=True)
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="panel-box"><div class="panel-title">Промени статус (извинено/неизвинено), часове или изтрий ред</div>', unsafe_allow_html=True)
        abs_mask = st.session_state.absences_df["Ученик"] == selected_student
        edited_abs = st.data_editor(
            st.session_state.absences_df[abs_mask],
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "Ученик": st.column_config.SelectboxColumn("Ученик", options=STUDENTS, required=True),
                "Предмет": st.column_config.SelectboxColumn("Предмет", options=SUBJECTS, required=True),
                "Тип": st.column_config.SelectboxColumn("Тип", options=["Неизвинено", "Извинено", "Закъснение"], required=True),
                "Часове": st.column_config.NumberColumn("Часове", min_value=0.5, max_value=8.0, step=0.5, required=True),
                "Дата": st.column_config.TextColumn("Дата", required=True),
            },
            key=f"editor_abs_{selected_student}",
        )
        if st.button("Запази промените в отсъствията"):
            other_abs = st.session_state.absences_df[~abs_mask]
            edited_abs["Ученик"] = selected_student
            st.session_state.absences_df = pd.concat([other_abs, edited_abs], ignore_index=True)
            st.success("Отсъствията са актуализирани.")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown('<div class="panel-box"><div class="panel-title">Отсъствия на ученика</div>', unsafe_allow_html=True)
        st.dataframe(s_abs, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

# --- SECTION 4: ОТЗИВИ ---
elif nav == "Отзиви":
    if role == "Учител":
        st.markdown('<div class="panel-box"><div class="panel-title">Нова похвала или забележка</div>', unsafe_allow_html=True)
        with st.form("add_rem", clear_on_submit=True):
            r1, r2, r3 = st.columns(3)
            r_student = r1.selectbox("Ученик", STUDENTS, index=STUDENTS.index(selected_student))
            r_type = r2.selectbox("Тип", ["Похвала", "Забележка"])
            r_teacher = r3.text_input("Учител", value="Г-н Димитров")
            r_text = st.text_input("Текст на отзива")
            if st.form_submit_button("Запази отзив"):
                if r_text.strip():
                    new_rem = pd.DataFrame([{
                        "Ученик": r_student,
                        "Тип": r_type,
                        "Текст": r_text.strip(),
                        "Учител": r_teacher.strip() or "Учител",
                        "Дата": str(date.today()),
                    }])
                    st.session_state.remarks_df = pd.concat([st.session_state.remarks_df, new_rem], ignore_index=True)
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="panel-box"><div class="panel-title">Редактирай или изтрий отзиви</div>', unsafe_allow_html=True)
        rem_mask = st.session_state.remarks_df["Ученик"] == selected_student
        edited_rem = st.data_editor(
            st.session_state.remarks_df[rem_mask],
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "Ученик": st.column_config.SelectboxColumn("Ученик", options=STUDENTS, required=True),
                "Тип": st.column_config.SelectboxColumn("Тип", options=["Похвала", "Забележка"], required=True),
                "Текст": st.column_config.TextColumn("Текст", required=True),
                "Учител": st.column_config.TextColumn("Учител", required=True),
                "Дата": st.column_config.TextColumn("Дата", required=True),
            },
            key=f"editor_rem_{selected_student}",
        )
        if st.button("Запази промените в отзивите"):
            other_rem = st.session_state.remarks_df[~rem_mask]
            edited_rem["Ученик"] = selected_student
            st.session_state.remarks_df = pd.concat([other_rem, edited_rem], ignore_index=True)
            st.success("Отзивите са актуализирани.")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown('<div class="panel-box"><div class="panel-title">Отзиви за ученика</div>', unsafe_allow_html=True)
        if s_rem.empty:
            st.write("Няма въведени отзиви.")
        for _, row in s_rem.iterrows():
            if row["Тип"] == "Похвала":
                st.success(f"**{row['Дата']} • {row['Учител']} ({row['Тип']}):** {row['Текст']}")
            else:
                st.warning(f"**{row['Дата']} • {row['Учител']} ({row['Тип']}):** {row['Текст']}")
        st.markdown("</div>", unsafe_allow_html=True)
st.write("gemini.google.com")
