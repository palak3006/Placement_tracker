import streamlit as st
import mysql.connector as s
import pandas as pd

# ---------- Database Setup ----------
conn = s.connect(
    host="localhost",
    user="root",
    passwd="palak302006",   # <-- use your password
    database="placement_tracker"  # <-- MySQL database (without .db)
)
cur = conn.cursor()

cur.execute('''
CREATE TABLE IF NOT EXISTS tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category VARCHAR(50),
    topic TEXT,
    date DATE,
    status VARCHAR(20)
)
''')
conn.commit()

# ---------- Functions ----------
def add_task(category, topic, date, status="Pending", priority = 'Medium'):
    cur.execute("INSERT INTO tasks (category, topic, date, status, priority) VALUES (%s, %s, %s, %s, %s)",
                (category, topic, date, status, priority))
    conn.commit()

def view_tasks():
    cur.execute("SELECT * FROM tasks")
    rows = cur.fetchall()
    return pd.DataFrame(rows, columns=["ID", "Category", "Topic", "Date", "Status", "Priority"])

def update_status(task_id, status):
    cur.execute("UPDATE tasks SET status=%s WHERE id=%s", (status, task_id))
    conn.commit()

def delete_task(task_id):
    cur.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
    conn.commit()

# ---------- Streamlit UI ----------
st.title("📘 Placement Preparation Tracker")

menu = ["Add Task", "View Tasks", "Progress Report"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Add Task":
    st.subheader("➕ Add New Task")
    category = st.selectbox("Category", ["DSA", "OS", "DBMS", "CN", "Aptitude", "HR"])
    topic = st.text_input("Topic")
    date = st.date_input("Deadline")
    status = st.selectbox("Status", ["Pending", "In-progress", "Completed"])
    priority = st.selectbox("Priority", ['Low', 'Medium', 'High'])
    if st.button("Add Task"):
        add_task(category, topic, str(date), status, priority)
        st.success("Task added successfully!")

elif choice == "View Tasks":
    st.subheader("📋 All Tasks")
    df = view_tasks()
    st.dataframe(df)
    if not df.empty:
        task_id = st.number_input("Enter Task ID to update/delete", min_value=1, step=1)
        action = st.radio("Action", ["Update Status", "Delete"])
        if action == "Update Status":
            new_status = st.selectbox("New Status", ["Pending", "In-progress", "Completed"])
            if st.button("Update"):
                update_status(task_id, new_status)
                st.success("Task updated!")
        elif action == "Delete":
            if st.button("Delete"):
                delete_task(task_id)
                st.success("Task deleted!")

elif choice == "Progress Report":
    st.subheader("📊 Progress Report")
    df = view_tasks()
    if not df.empty:
        progress = df.groupby("Category")["Status"].apply(lambda x: (x=="Completed").sum())
        total = df["Category"].value_counts()
        report = pd.DataFrame({"Completed": progress, "Total": total})
        st.dataframe(report)

        # Bar Chart
        st.bar_chart(report["Completed"] / report["Total"])
    else:
        st.warning("No tasks found!")
