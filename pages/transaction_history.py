import streamlit as st
import pandas as pd
import io
from datetime import datetime
from helpers.firebase_helpers import db

st.set_page_config(page_title="Transaction History", layout="wide")

#  AUTH GUARD 
if "logged_in" not in st.session_state or not st.session_state.logged_in:
    st.switch_page("Home.py")
    st.stop()

#  LATEST STUDENT NAME 
def update_student_names(records):
    students = db.child("students").get().val() or {}
    updated_records = []
    for record in records:
        txn = record.copy()
        student_id = txn.get("student_id")
        if student_id:
            student = students.get(str(student_id))
            if student:
                txn["student_name"] = student.get(
                    "name",
                    txn.get("student_name", "")
                )
        updated_records.append(txn)
    return updated_records

#  VIEW STATE 
if "txn_view" not in st.session_state:
    st.session_state.txn_view = "All"

#  HEADER 
st.markdown("""
<style>
div.stButton > button {
    background-color: #263A5B;
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    height: 42px;
}

div.stButton > button:hover {
    background-color: #3D5A80;
    color: white;
    border: none;
}
</style>
""", unsafe_allow_html=True)

#  DOWNLOAD CSV DIALOG 
@st.dialog("Download Transaction History?")
def download_csv_dialog():
    st.write(
        "Do you want to download all transaction history as a CSV file?"
    )
    st.caption(
        "All transaction records will be included, regardless of the selected date or filters."
    )
    # Get all transaction history
    history_data = db.child("history").get().val() or {}
    updated_history = update_student_names(
        list(history_data.values())
    )
    df_download = pd.DataFrame(updated_history)
    required_cols = [
        "timestamp",
        "action",
        "book_id",
        "title",
        "author",
        "student_name",
        "student_id"
    ]
    for col in required_cols:
        if col not in df_download.columns:
            df_download[col] = ""
    csv_buffer = io.StringIO()
    df_download.to_csv(csv_buffer, index=False)
    col_yes, col_no = st.columns(2)
    with col_yes:
        st.download_button(
            "Yes, Download",
            data=csv_buffer.getvalue(),
            file_name="transaction_history.csv",
            mime="text/csv",
            use_container_width=True
        )
    with col_no:
        if st.button("Cancel", use_container_width=True):
            st.rerun()

#  CLEAR HISTORY DIALOG 
@st.dialog("Clear Transaction History?")
def clear_history_dialog():
    st.write(
        "Are you sure you want to clear completed book transactions?"
    )
    st.caption(
        "Only transactions for returned books will be deleted. "
        "Transactions for books that are still issued will be kept."
    )
    col_yes, col_no = st.columns(2)
    with col_yes:
        if st.button("Yes, Clear", use_container_width=True):
            history_data = db.child("history").get().val() or {}
            # Group history records by book ID
            book_records = {}
            for history_id, record in history_data.items():
                book_id = record.get("book_id")
                if book_id:
                    book_records.setdefault(book_id, []).append(
                        (history_id, record)
                    )
            deleted_count = 0
            # Match each checkout with its return
            for book_id, records in book_records.items():
                records.sort(
                    key=lambda item: item[1].get("timestamp", "")
                )
                pending_checkout = None
                for history_id, record in records:
                    action = record.get("action")
                    if action == "Check-Out":
                        pending_checkout = history_id
                    elif action == "Return" and pending_checkout:
                        # Delete both completed transaction records
                        db.child("history").child(
                            pending_checkout
                        ).remove()
                        db.child("history").child(
                            history_id
                        ).remove()
                        deleted_count += 2
                        pending_checkout = None
            st.success(
                f"{deleted_count} transaction records cleared successfully!"
            )
            st.rerun()
    with col_no:
        if st.button("Cancel", use_container_width=True):
            st.rerun()
col1, col2, col3, col4 = st.columns(4)
with col1:
    if st.button("Issued Book", use_container_width=True):
        st.session_state.txn_view = "Check-Out"
        st.rerun()
with col2:
    if st.button("Returned Book", use_container_width=True):
        st.session_state.txn_view = "Return"
        st.rerun()
with col3:
    if st.button("Download CSV", use_container_width=True):
        download_csv_dialog()
with col4:
    if st.button("Clear History", use_container_width=True):
        clear_history_dialog()

#  TITLE 
st.subheader("Transaction History")

#  LOAD DATA 
history = db.child("history").get().val() or {}

#  EMPTY DATA HANDLING 
if history:
    updated_history = update_student_names(
        list(history.values())
    )
    df_all = pd.DataFrame(updated_history)
else:
    df_all = pd.DataFrame()

# Ensure columns exist
required_cols = [
    "timestamp",
    "action",
    "book_id",
    "title",
    "author",
    "student_name",
    "student_id"
]
for col in required_cols:
    if col not in df_all.columns:
        df_all[col] = ""

# Sort newest transactions first
if not df_all.empty:
    df_all = df_all.sort_values("timestamp", ascending=False)

#  DATE CONVERSION 
df_all["transaction_datetime"] = pd.to_datetime(
    df_all["timestamp"],
    format="%Y-%m-%d %H:%M:%S",
    errors="coerce"
)
today = datetime.now().date()

# TODAY SUMMARY 
today_df = df_all[
    df_all["transaction_datetime"].dt.date == today
]
today_total = len(today_df)
today_checkouts = len(
    today_df[today_df["action"] == "Check-Out"]
)
today_returns = len(
    today_df[today_df["action"] == "Return"]
)
#  SUMMARY CARD STYLING
st.markdown("""
<style>
.summary-card {
    border: 1px solid #D9DEE7;
    border-radius: 12px;
    padding: 20px;
    background-color: white;
    min-height: 110px;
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
#  SUMMARY CARDS 
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class="summary-card">
        <div class="summary-title">Today's Total Transactions</div>
        <div class="summary-value">{today_total}</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="summary-card">
        <div class="summary-title">Today's Checkouts</div>
        <div class="summary-value">{today_checkouts}</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="summary-card">
        <div class="summary-title">Today's Returns</div>
        <div class="summary-value">{today_returns}</div>
    </div>
    """, unsafe_allow_html=True)
st.write("")

#  SELECT TRANSACTION DATE 
selected_date = st.date_input(
    "Select Transaction Date",
    value=today,
    format="DD/MM/YYYY"
)

#  COPY FOR VIEW 
df_view = df_all.copy()

# Filter selected date
df_view = df_view[
    df_view["transaction_datetime"].dt.date == selected_date
]

#  SEARCH 
search = st.text_input("Search (Book / Student / ID)").lower()
if search:
    df_view = df_view[
        df_view.astype(str)
        .apply(
            lambda row: row.str.lower().str.contains(
                search, regex=False
            ).any(),
            axis=1
        )
    ]

#  FILTER VIEW 
if st.session_state.txn_view == "Check-Out":
    df_view = df_view[df_view["action"] == "Check-Out"]
elif st.session_state.txn_view == "Return":
    df_view = df_view[df_view["action"] == "Return"]
#  DISPLAY TABLE 
st.markdown("### Transaction Records")
display_cols = [
    "timestamp",
    "action",
    "book_id",
    "title",
    "author",
    "student_name",
    "student_id",
]
if not df_view.empty:
    df_display = df_view[display_cols].copy()
    # Format timestamp for display only
    df_display["timestamp"] = (
        pd.to_datetime(
            df_display["timestamp"],
            format="%Y-%m-%d %H:%M:%S",
            errors="coerce"
        )
        .dt.strftime("%d %b %Y, %I:%M %p")
    )
    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No transactions found for the selected date.")
