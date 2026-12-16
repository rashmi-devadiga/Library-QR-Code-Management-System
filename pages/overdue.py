import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from helpers.firebase_helpers import db

st.set_page_config(page_title="Overdue Books", layout="wide")

#  AUTH CHECK 
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.switch_page("Home.py")
    st.stop()

#  HEADING 
st.subheader("Overdue Books")

# Fetch books data
books = db.child("books").get().val() or {}
overdue_books = []
for book_id, book in books.items():
    if book.get("status") == "Issued":
        issue_date_str = book.get("issue_date")
        try:
            issue_date = datetime.strptime(issue_date_str, "%Y-%m-%d")
            due_date = issue_date + timedelta(days=10)
            if datetime.now() > due_date:
                days_overdue = (datetime.now() - due_date).days
                penalty = days_overdue * 10  # ₹10 per day overdue
                student_id = book.get("issued_to", "Unknown")
                student_name = "Unknown"
                if student_id != "Unknown":
                    student = db.child("students").child(student_id).get().val()
                    if student:
                        student_name = student.get("name", "Unknown")
                overdue_books.append({
                    "Book ID": book_id,
                    "Title": book.get("title", "Unknown"),
                    "Author": book.get("author", "Unknown"),
                    "Student ID": student_id,
                    "Student Name": student_name,
                    "Issue Date": issue_date.strftime("%d/%m/%Y"),
                    "Days Overdue": days_overdue,
                    "Penalty (₹)": penalty
                })
        except Exception:
            continue

#  SUMMARY CARDS 
total_books = len(overdue_books)
total_students = len(set(
    book["Student ID"]
    for book in overdue_books
    if book["Student ID"] != "Unknown"
))
total_penalty = sum(book["Penalty (₹)"] for book in overdue_books)
st.markdown("""
<style>
.summary-card {
    border: 1px solid #D9DEE7;
    border-radius: 12px;
    padding: 20px;
    background-color: white;
    text-align: left;
    min-height: 115px;
}

.summary-title {
    font-size: 15px;
    color: #555555;
    font-weight: 500;
}

.summary-value {
    font-size: 30px;
    font-weight: 700;
    color: #263A5B;
    margin-top: 8px;
}
</style>
""", unsafe_allow_html=True)
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class="summary-card">
        <div class="summary-title">Total Books</div>
        <div class="summary-value">{total_books}</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="summary-card">
        <div class="summary-title">Students</div>
        <div class="summary-value">{total_students}</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="summary-card">
        <div class="summary-title">Total Penalty</div>
        <div class="summary-value">₹{total_penalty}</div>
    </div>
    """, unsafe_allow_html=True)
st.write("")

#  SEARCH BAR 
search = st.text_input(
    "Search books or students..."
)

#  OVERDUE BOOK DETAILS 
st.markdown("### Overdue Book Details")
if overdue_books:
    df = pd.DataFrame(overdue_books)

    # Search functionality
    if search:
        search_columns = [
            "Book ID",
            "Title",
            "Author",
            "Student ID",
            "Student Name"
        ]
        mask = df[search_columns].astype(str).apply(
            lambda column: column.str.contains(
                search, case=False, na=False
            )
        ).any(axis=1)
        df = df[mask]
    st.data_editor(
        df,
        use_container_width=True,
        hide_index=True,
        disabled=True,
        key="overdue_table"
    )
    if df.empty:
        st.info("No matching overdue books found.")
else:
    st.info("No overdue books at this time.")
