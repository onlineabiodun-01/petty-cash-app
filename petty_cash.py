import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# --- DATABASE SETUP ---
conn = sqlite3.connect('ledger.db')
c = conn.cursor()

# Create table with a NEW column: 'category'
c.execute('''
    CREATE TABLE IF NOT EXISTS expenses (
        date TEXT,
        category TEXT,
        description TEXT,
        amount REAL
    )
''')
conn.commit()

# --- THE APP INTERFACE ---
st.title("💸 Pro Petty Cash Manager")

# --- SECTION 1: ENTER DATA ---
with st.form("expense_form", clear_on_submit=True):
    col1, col2, col3 = st.columns(3)
    
    # Dropdown for Category
    cat = col1.selectbox("Category", ["Transport", "Food", "Office Supplies", "Utilities", "Other"])
    desc = col2.text_input("Description")
    amt = col3.number_input("Amount (₦)", min_value=0.0, step=500.0)
    
    submitted = st.form_submit_button("📥 Post to Ledger")

    if submitted and desc:
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO expenses VALUES (?, ?, ?, ?)", (current_time, cat, desc, amt))
        conn.commit()
        st.success(f"✅ Posted to {cat}")

# --- SECTION 2: VIEW & ANALYZE ---
st.divider()
col_left, col_right = st.columns([2, 1])

# Get Data
df = pd.read_sql_query("SELECT * FROM expenses ORDER BY date DESC", conn)

with col_left:
    st.subheader("📜 Transaction Log")
    st.dataframe(df, use_container_width=True)

with col_right:
    st.subheader("📊 Summary")
    if not df.empty:
        # Pivot Table logic (Group by Category)
        summary = df.groupby("category")["amount"].sum()
        st.dataframe(summary)
        # ... inside the "with col_right:" block ...
        
        # 1. VISUALIZE IT
        st.write("### Spending Breakdown")
        st.pyplot(df.groupby("category")["amount"].sum().plot.pie(autopct="%1.1f%%").figure)
        
        # ... the download button is below here ...
        # DOWNLOAD BUTTON
        # Convert the dataframe to CSV for Excel
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download to Excel",
            data=csv,
            file_name='petty_cash_report.csv',
            mime='text/csv',
        )

conn.close()