import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="ШКОЛО | Електронен дневник",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        /* Top & Sidebar Shkolo-inspired styling */
        [data-testid="stSidebar"] {
            background-color: #2b4c7e;
        }
        [data-testid="stSidebar"] * {
            color: #ffffff !important;
        }
        .shkolo-topbar {
            background: #1f3a60;
            color: #ffffff;
            padding: 10px 18px;
            border-radius: 6px;
            margin-bottom: 14px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-weight: 600;
        }
        .kpi-card {
            border-radius: 4px;
            padding: 14px 16px;
            color: #ffffff;
            margin-bottom: 12px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        }
        .kpi-value {
            font-size: 28px;
            font-weight: 700;
            line-height: 1.1;
        }
        .kpi-label {
            font-size: 13px;
            opacity: 0.95;
            margin-top: 4px;
        }
        .panel-box {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 4px;
            padding: 14px;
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
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar navigation
st.sidebar.markdown("### 📘 ШКОЛО")
nav = st.sidebar.radio(
    "Навигация",
    ["Начало", "Дневник и оценки", "Отсъствия", "Съобщения", "Събития"],
    label_visibility="collapsed",
)

st.sidebar.markdown("---")
st.sidebar.caption("Тестово училище — Пловдив")

# Top header bar
st.markdown(
    '<div class="shkolo-topbar"><span>ШКОЛО — Електронен дневник</span><span>Учебна година 2026/2027</span></div>',
    unsafe_allow_html=True,
)

# KPI Row (6 tiles matching screenshot color rhythm)
kpis = [
    ("4.25", "Среден успех", "#2196f3"),
    ("253", "Оценки", "#00bcd4"),
    ("244", "Отсъствия", "#e53935"),
    ("118", "Закъснения", "#fbc02d"),
    ("69", "Съобщения", "#8e24aa"),
    ("13", "Събития", "#2e7d32"),
]

kpi_cols = st.columns(6)
for col, (val, label, color) in zip(kpi_cols, kpis):
    with col:
        st.markdown(
            f"""
            <div class="kpi-card" style="background-color: {color};">
                <div class="kpi-value">{val}</div>
                <div class="kpi-label">{label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# Middle Row: Two trend charts
weeks = ["Седмица 1", "Седмица 2", "Седмица 3", "Седмица 4", "Седмица 5", "Седмица 6"]
grade_trend = pd.DataFrame(
    {"Среден успех": [4.10, 4.18, 4.15, 4.22, 4.24, 4.25]},
    index=weeks,
)
absence_trend = pd.DataFrame(
    {"Отсъствия": [42, 35, 58, 31, 49, 24]},
    index=weeks,
)

chart_left, chart_right = st.columns(2)
with chart_left:
    st.markdown('<div class="panel-box"><div class="panel-title">Среден успех (по седмици)</div>', unsafe_allow_html=True)
    st.line_chart(grade_trend, height=220)
    st.markdown("</div>", unsafe_allow_html=True)

with chart_right:
    st.markdown('<div class="panel-box"><div class="panel-title">Отсъствия (по седмици)</div>', unsafe_allow_html=True)
    st.line_chart(absence_trend, height=220)
    st.markdown("</div>", unsafe_allow_html=True)

# Bottom Row: Three summary columns
b1, b2, b3 = st.columns(3)

with b1:
    st.markdown('<div class="panel-box"><div class="panel-title">Най-добри класове</div>', unsafe_allow_html=True)
    st.dataframe(
        pd.DataFrame({"Клас": ["12 А", "11 Б", "10 А"], "Успех": [5.68, 5.54, 5.41]}),
        hide_index=True,
        use_container_width=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with b2:
    st.markdown('<div class="panel-box"><div class="panel-title">Активни ученици</div>', unsafe_allow_html=True)
    st.dataframe(
        pd.DataFrame({"Ученик": ["Елена Николова", "Георги Иванов", "София Димитрова"], "Оценки": [18, 16, 15]}),
        hide_index=True,
        use_container_width=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with b3:
    st.markdown('<div class="panel-box"><div class="panel-title">Активни учители</div>', unsafe_allow_html=True)
    st.dataframe(
        pd.DataFrame({"Учител": ["Г-жа Петрова", "Г-н Георгиев", "Г-жа Стоянова"], "Вписани": [64, 58, 51]}),
        hide_index=True,
        use_container_width=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)
