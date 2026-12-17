import base64
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from helpers.firebase_helpers import db

# PAGE CONFIG 
st.set_page_config(page_title="Student Library Portal", layout="wide")

#  HIDE SIDEBAR
st.markdown("""
<style>
[data-testid="stSidebar"] {
    display: none;
}
[data-testid="collapsedControl"] {
    display: none;
}

/* NAVIGATION */
.nav-title {
    font-size: 25px;
    font-weight: 700;
    color: #263A5B;
    margin-bottom: 5px;
}

hr {
    margin-top: 10px;
    margin-bottom: 20px;
    border-color: #E0E4EA;
}

/* BUTTONS */
div.stButton > button {
    background-color: #263A5B;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    height: 40px;
}

div.stButton > button:hover {
    background-color: #3D5A80;
    color: white;
    border: none;
}

/* WELCOME */
.welcome-title {
    font-size: 30px;
    font-weight: 700;
    color: #263A5B;
    margin-bottom: 5px;
}

.welcome-subtitle {
    color: #687386;
    font-size: 15px;
    margin-bottom: 18px;
}

.student-id {
    display: inline-block;
    background: #EAF0F8;
    color: #263A5B;
    padding: 8px 16px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 600;
}

/* SUMMARY CARDS */
.summary-card {
    background: white;
    border: 1px solid #E0E4EA;
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    min-height: 110px;
}

.card-title {
    font-size: 14px;
    font-weight: 500;
    color: #687386;
    margin-bottom: 10px;
}

.card-value {
    font-size: 29px;
    font-weight: 700;
    color: #263A5B;
}

/* REWARDS */
.reward-card {
    background: #F3F6FB;
    border: 1px solid #DCE4EF;
    border-radius: 12px;
    padding: 22px;
    margin-top: 10px;
}

.reward-title {
    color: #263A5B;
    font-size: 19px;
    font-weight: 700;
    margin-bottom: 8px;
}

.reward-text {
    color: #687386;
    font-size: 14px;
}

/* STUDENT NAVIGATION - MOBILE RESPONSIVE */
@media (max-width: 768px) {

    [class*="st-key-student-nav"] [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-wrap: wrap !important;
        gap: 8px !important;
    }

    [class*="st-key-student-nav"] [data-testid="stHorizontalBlock"] > div {
        flex: 1 1 calc(33.33% - 8px) !important;
        min-width: calc(33.33% - 8px) !important;
    }

    [class*="st-key-student-nav"] button {
        font-size: 13px !important;
        padding: 5px !important;
        min-height: 42px !important;
    }

    /* PLATINUM ACHIEVEMENTS - MOBILE */
    [class*="st-key-platinum-achievements"] [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-wrap: nowrap !important;
        align-items: center !important;
        gap: 8px !important;
    }

    [class*="st-key-platinum-achievements"] [data-testid="stHorizontalBlock"] > div {
        min-width: 0 !important;
    }

    /* REWARDS HEADING - MOBILE */
    [class*="st-key-rewards-heading"] [data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-wrap: nowrap !important;
        align-items: center !important;
        gap: 8px !important;
    }

    [class*="st-key-rewards-heading"] [data-testid="stHorizontalBlock"] > div {
        min-width: 0 !important;
    }
}

/* STUDENT OVERVIEW - 2 COLUMN MOBILE GRID */
[class*="st-key-student-overview"] [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-wrap: wrap !important;
    column-gap: 8px !important;
    row-gap: 16px !important;
}

[class*="st-key-student-overview"] [data-testid="stHorizontalBlock"] > div {
    flex: 1 1 calc(50% - 8px) !important;
    min-width: calc(50% - 8px) !important;
    max-width: calc(50% - 8px) !important;
}
</style>
""", unsafe_allow_html=True)

#  SECURITY 
if (
    st.session_state.get("role") != "student"
    or not st.session_state.get("logged_in", False)
):
    st.error("Please login to access the student portal.")
    st.stop()
student_id = st.session_state.student_id
student = db.child("students").child(student_id).get().val()
if not student:
    st.error("Student not found")
    st.stop()

student_name = student.get("name", "Student")

#  NAVIGATION STATE 
if "portal_view" not in st.session_state:
    st.session_state.portal_view = "Home"

#  FETCH DATA 
books = db.child("books").get().val() or {}
history = db.child("history").get().val() or {}
issued_rows = []
history_rows = []
issued_count = 0
overdue_count = 0
total_fine = 0

#  CURRENTLY BORROWED BOOKS 
for book_id, book in books.items():
    if (
        book.get("status") == "Issued"
        and book.get("issued_to") == student_id
    ):
        try:
            issue_date = datetime.strptime(
                book["issue_date"], "%Y-%m-%d"
            )
            due_date = issue_date + timedelta(days=10)
            overdue = datetime.now() > due_date
            if overdue:
                days = (datetime.now() - due_date).days
                fine = days * 10
                overdue_count += 1
                total_fine += fine
                status = f"Overdue (₹{fine})"
            else:
                status = "Issued"
            issued_count += 1
            issued_rows.append({
                "Book ID": book_id,
                "Title": book.get("title", ""),
                "Issue Date": issue_date.strftime("%d/%m/%Y"),
                "Due Date": due_date.strftime("%d/%m/%Y"),
                "Status": status,
                "Image": book.get("image", ""),
                "Image URL": book.get("image_url", "")
            })
        except (ValueError, KeyError, TypeError):
            continue

#  TRANSACTION HISTORY 
for txn in history.values():
    if not isinstance(txn, dict):
        continue
    if txn.get("student_id") == student_id:
        history_rows.append({
            "Date": txn.get("timestamp", ""),
            "Action": txn.get("action", ""),
            "Book": txn.get("title", ""),
            "Author": txn.get("author", "")
        })

#  TOP NAVIGATION 
# Get reward details
reward_points = int(student.get("reward_points", 0))
if reward_points >= 75:
    reward_level = "Platinum"
elif reward_points >= 50:
    reward_level = "Gold"
elif reward_points >= 25:
    reward_level = "Silver"
else:
    reward_level = "Bronze"
# Calculate points needed for next level
if reward_points < 25:
    next_level = "Silver"
    points_remaining = 25 - reward_points
elif reward_points < 50:
    next_level = "Gold"
    points_remaining = 50 - reward_points
elif reward_points < 75:
    next_level = "Platinum"
    points_remaining = 75 - reward_points
else:
    next_level = "Platinum"
    points_remaining = 100 - reward_points

# Header
col1, col2 = st.columns([3, 1])
with col1:
    st.markdown(
        '<div class="nav-title">Student Library Portal</div>',
        unsafe_allow_html=True
    )
with col2:
    st.markdown(f"""
        <div style="text-align:right; line-height:1.5;">
            <div style="font-size:16px; font-weight:700; color:#B8860B;">
                {reward_level}
            </div>
            <div style="font-size:14px; font-weight:600; color:#172B4D;">
                {reward_points} points
            </div>
            <div style="font-size:11px; color:#777;">
                Your current reward level
            </div>
            <div style="font-size:11px; color:#218838;">
                {points_remaining} points to reach {next_level}
            </div>
        </div>
    """, unsafe_allow_html=True)
st.divider()

with st.container(key="student-nav"):
    nav1, nav2, nav3, nav4, nav5, nav6 = st.columns(
        [1, 1, 1, 1, 1, 1]
    )
    with nav1:
        if st.button(
            "Home",
            use_container_width=True,
            type="primary" if st.session_state.portal_view == "Home" else "secondary"
        ):
            st.session_state.portal_view = "Home"
            st.rerun()
    with nav2:
        if st.button("Browse", use_container_width=True):
            st.switch_page("pages/student/browse_books.py")
    with nav3:
        if st.button(
            "My Books",
            use_container_width=True,
            type="primary" if st.session_state.portal_view == "My Books" else "secondary"
        ):
            st.session_state.portal_view = "My Books"
            st.rerun()
    with nav4:
        if st.button(
            "History",
            use_container_width=True,
            type="primary" if st.session_state.portal_view == "History" else "secondary"
        ):
            st.session_state.portal_view = "History"
            st.rerun()
    with nav5:
        if st.button(
            "Rewards",
            use_container_width=True,
            type="primary" if st.session_state.portal_view == "Rewards" else "secondary"
        ):
            st.session_state.portal_view = "Rewards"
            st.rerun()
    with nav6:
        if st.button("Logout", use_container_width=True):
            st.session_state.clear()
            st.rerun()

#  HOME VIEW 
if st.session_state.portal_view == "Home":
    # WELCOME SECTION
    st.markdown(
        f'<div class="welcome-title">Hello, {student_name}!</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        """
        <div class="welcome-subtitle">
            Welcome back! Explore books, keep track of your borrowed books
            and stay updated with your reading journey.
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown(
        f'<span class="student-id">Student ID: {student_id}</span>',
        unsafe_allow_html=True
    )
    st.write("")
    # LIBRARY OVERVIEW
    st.markdown("### Library Overview")
    with st.container(key="student-overview"):
        c1, c2, c3, c4 = st.columns(4)
        summary_data = [
            ("Books Issued", issued_count),
            ("Overdue Books", overdue_count),
            ("Fine (₹)", total_fine),
            ("Total Transactions", len(history_rows))
        ]
        for col, (title, value) in zip(
            [c1, c2, c3, c4], summary_data
        ):
            with col:
                st.markdown(f"""
                <div class="summary-card">
                    <div class="card-title">{title}</div>
                    <div class="card-value">{value}</div>
                </div>
                """, unsafe_allow_html=True)
    st.write("")
    # CURRENTLY BORROWED BOOKS
    st.markdown("### Currently Borrowed Books")
    if issued_rows:
        for book in issued_rows:
            with st.container(border=True):
                col1, col2 = st.columns([1, 4])
                # BOOK IMAGE
                with col1:
                    image_data = book.get("Image", "")
                    if image_data:
                        try:
                            if image_data.startswith("data:image"):
                                image_data = image_data.split(",", 1)[1]
                            image_bytes = base64.b64decode(image_data)
                            st.image(image_bytes, width=110)
                        except Exception:
                            st.caption("Unable to display image")
                    elif book.get("Image URL"):
                        st.image(book["Image URL"], width=110)
                    else:
                        st.caption("No cover image")
                # BOOK DETAILS
                with col2:
                    st.write(f"**Book ID:** {book['Book ID']}")
                    st.write(f"**Title:** {book['Title']}")
                    st.write(f"**Issue Date:** {book['Issue Date']}")
                    st.write(f"**Due Date:** {book['Due Date']}")
                    if book["Status"] == "Issued":
                        st.markdown(
                            '<span style="background:#FFF3CD;color:#856404;'
                            'padding:5px 12px;border-radius:15px;'
                            'font-size:12px;">Issued</span>',
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown(
                            f'<span style="background:#FDE2E2;color:#DC2626;'
                            f'padding:5px 12px;border-radius:15px;'
                            f'font-size:12px;">{book["Status"]}</span>',
                            unsafe_allow_html=True
                        )
    else:
        st.info("You don't have any books borrowed currently.")

#  MY BOOKS VIEW 
elif st.session_state.portal_view == "My Books":
    st.markdown("### My Borrowed Books")
    st.caption("View the books you have currently borrowed.")
    if issued_rows:
        for book in issued_rows:
            with st.container(border=True):
                col1, col2 = st.columns([1, 4])
                # BOOK IMAGE
                with col1:
                    image_data = book.get("Image", "")
                    if image_data:
                        try:
                            if image_data.startswith("data:image"):
                                image_data = image_data.split(",", 1)[1]
                            image_bytes = base64.b64decode(image_data)
                            st.image(image_bytes, width=110)
                        except Exception:
                            st.caption("Unable to display image")
                    elif book.get("Image URL"):
                        st.image(book["Image URL"], width=110)
                    else:
                        st.caption("No cover image")
                # BOOK DETAILS
                with col2:
                    st.write(f"**Book ID:** {book['Book ID']}")
                    st.write(f"**Title:** {book['Title']}")
                    st.write(f"**Issue Date:** {book['Issue Date']}")
                    st.write(f"**Due Date:** {book['Due Date']}")
                    if book["Status"] == "Issued":
                        st.markdown(
                            """
                            <span style="
                                background:#FFF3CD;
                                color:#856404;
                                padding:5px 12px;
                                border-radius:15px;
                                font-size:12px;
                            ">Issued</span>
                            """,
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown(
                            f"""
                            <span style="
                                background:#FDE2E2;
                                color:#DC2626;
                                padding:5px 12px;
                                border-radius:15px;
                                font-size:12px;
                            ">{book['Status']}</span>
                            """,
                            unsafe_allow_html=True
                        )
    else:
        st.info("You don't have any books borrowed currently.")

# HISTORY VIEW 
elif st.session_state.portal_view == "History":
    st.markdown("### Transaction History")
    st.caption("View your previous library transactions.")
    if history_rows:
        df = pd.DataFrame(history_rows)
        df = df.sort_values(
            "Date",
            ascending=False
        )
        df["Date"] = (
            pd.to_datetime(
                df["Date"],
                format="%Y-%m-%d %H:%M:%S",
                errors="coerce"
            )
            .dt.strftime("%d/%m/%Y, %I:%M %p")
        )
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No transaction history found.")

#  REWARDS VIEW 
elif st.session_state.portal_view == "Rewards":
    # Fetch the latest student data from Firebase
    student = db.child("students").child(student_id).get().val() or {}
    reward_points = int(student.get("reward_points", 0) or 0)
    platinum_count = int(student.get("platinum_count", 0) or 0)
    if reward_points >= 75:
        reward_level = "Platinum"
        next_level = "Platinum"
        points_remaining = 100 - reward_points
    elif reward_points >= 50:
        reward_level = "Gold"
        next_level = "Platinum"
        points_remaining = 75 - reward_points
    elif reward_points >= 25:
        reward_level = "Silver"
        next_level = "Gold"
        points_remaining = 50 - reward_points
    else:
        reward_level = "Bronze"
        next_level = "Silver"
        points_remaining = 25 - reward_points

    with st.container(border=True):
        # Heading
        with st.container(key="rewards-heading"):
            col1, col2 = st.columns([5, 1])
            with col1:
                st.markdown("### My Reading Rewards")
            with col2:
                st.markdown("""
                    <div style="
                        display: inline-block;
                        background-color: #E5F5E9;
                        color: #218838;
                        padding: 5px 13px;
                        border-radius: 20px;
                        font-size: 13px;
                        font-weight: 600;
                        text-align: center;
                    ">
                        Active
                    </div>
                """, unsafe_allow_html=True)
        # Current points
        st.markdown(
            f"<h1 style='color:#172B4D;'>{reward_points} Points</h1>",
            unsafe_allow_html=True
        )
        st.caption("Current reward points")
        st.markdown(
            f"""
            <div style="font-size:13px; color:#218838; margin-bottom:8px;">
                {points_remaining} points to reach {next_level}
            </div>
            """,
            unsafe_allow_html=True
        )
        # Progress bar
        st.progress(min(reward_points, 100) / 100)
        st.markdown(
            f"<h3 style='color:#B8860B;'>{reward_level} Level</h3>",
            unsafe_allow_html=True
        )
        st.divider()
        # Platinum Achievements
        st.markdown("### Platinum Achievements")
        with st.container(key="platinum-achievements"):
            col1, col2, col3 = st.columns([1, 5, 1])
            with col1:
                st.image("icons/trophy.png", width=55)
            with col2:
                st.markdown("**Platinum completed**")
                st.caption(
                    "Number of times the student has reached 100 points."
                )
            with col3:
                st.markdown(
                    f"<h2 style='text-align:center;color:#172B4D;'>"
                    f"{platinum_count}</h2>",
                    unsafe_allow_html=True
                )
