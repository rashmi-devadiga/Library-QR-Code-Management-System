import streamlit as st
from helpers.firebase_helpers import db

# SECURITY 
if (
    "role" not in st.session_state
    or st.session_state.role != "student"
    or not st.session_state.get("logged_in", False)
):
    st.switch_page("Home.py")
student_id = st.session_state.student_id

#  FETCH STUDENT 
student = db.child("students").child(student_id).get().val()
if not student:
    st.error("Student not found.")
    st.stop()
student_name = student.get("name", "Student")

#  HIDE SIDEBAR 
st.markdown("""
<style>
[data-testid="stSidebar"] {
    display: none;
}
[data-testid="collapsedControl"] {
    display: none;
}

/* Main page */
.stApp {
    background-color: #F7F8FA;
}

/* Rules heading */
.rules-heading {
    text-align: center;
    color: #263A5B;
    font-size: 30px;
    font-weight: 700;
    margin-bottom: 5px;
}

.rules-subtitle {
    text-align: center;
    color: #777777;
    font-size: 15px;
    margin-bottom: 25px;
}

/* Rule items */
.rule-item {
    padding: 13px 15px;
    border: 1px solid #E1E5EB;
    border-radius: 8px;
    margin-bottom: 12px;
    background-color: #FFFFFF;
}

.rule-title {
    font-size: 16px;
    font-weight: 600;
    color: #263A5B;
    margin-bottom: 5px;
}

.rule-description {
    font-size: 14px;
    color: #555555;
    line-height: 1.6;
}

.welcome-text {
    text-align: center;
    color: #263A5B;
    font-size: 16px;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

#  HEADER 
st.markdown(
    '<div class="rules-heading">Library Rules & Regulations</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="rules-subtitle">'
    'Please read the following rules before accessing the Student Portal.'
    '</div>',
    unsafe_allow_html=True
)
st.markdown(
    f'<div class="welcome-text">Welcome, <b>{student_name}</b>'
    f' (Student ID: {student_id})</div>',
    unsafe_allow_html=True
)

#  LIBRARY RULES 
with st.container(border=True):
    st.markdown("### Library Guidelines")
    rules = [
        (
            "01. Borrowing Limit",
            "Students can borrow a maximum of 2 books at a time."
        ),
        (
            "02. Borrowing Period",
            "Each book can be borrowed for a period of 10 days."
        ),
        (
            "03. Late Return Fine",
            "A fine of ₹10 per day will be charged for each overdue book."
        ),
        (
            "04. Book Care",
            "Keep library books clean and in good condition. "
            "Do not tear pages, write on books or damage them."
        ),
        (
            "05. Book Return",
            "Students must return borrowed books on or before the due date."
        ),
        (
            "06. Lost or Damaged Books",
            "Students are responsible for lost or damaged library books."
        ),
        (
            "07. Library Discipline",
            "Maintain silence and follow library staff instructions."
        )
    ]
    for title, description in rules:
        st.markdown(f"""
        <div class="rule-item">
            <div class="rule-title">{title}</div>
            <div class="rule-description">{description}</div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("---")
    st.info(
        "Please follow all library rules and return books within "
        "the specified borrowing period."
    )
    #  OK BUTTON 
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button(
            "OK",
            use_container_width=True,
            type="primary"
        ):
            st.switch_page("pages/student/student_status.py")
