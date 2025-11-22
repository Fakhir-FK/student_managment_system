# ui/app.py
import streamlit as st
from services.manager import StudentManager
import pandas as pd

st.set_page_config(page_title="Student Management System", layout="wide")
manager = StudentManager("data/students.json")



st.title("Student Management System")

# --- Add student form ---
with st.expander("Add new student", expanded=False):
    with st.form("add_student_form"):
        name = st.text_input("Full name")
        age = st.number_input("Age", min_value=3, max_value=120, value=15, step=1)
        grade = st.text_input("Grade (e.g., 10, A, Year 2)", value="10")
        gpa = st.number_input("GPA / Score (0-100)", min_value=0.0, max_value=100.0, value=75.0, step=0.1)
        notes = st.text_area("Notes (optional)")
        submitted = st.form_submit_button("Add student")
        if submitted:
            try:
                new = manager.add_student({
                    "id": "", "name": name.strip(), "age": int(age),
                    "grade": grade.strip(), "gpa": float(gpa), "notes": notes.strip()
                })
                st.success(f"Student added: {new.name} (id: {new.id})")
            except Exception as e:
                st.error(f"Error adding student: {e}")

# --- Search and filters ---
st.subheader("Search & Filters")
col1, col2, col3, col4 = st.columns([3,2,2,2])
with col1:
    search_q = st.text_input("Search (name, id, grade, notes)")
with col2:
    min_age = st.number_input("Min age", min_value=0, max_value=200, value=0, step=1)
with col3:
    max_age = st.number_input("Max age", min_value=0, max_value=200, value=200, step=1)
with col4:
    min_gpa = st.number_input("Min score (0-100)", min_value=0.0, max_value=100.0, value=0.0, step=0.1)

grade_filter = st.text_input("Filter by exact grade (leave empty to ignore)")

# gather filtered data
if search_q:
    students = manager.search(search_q)
else:
    students = manager.list_students()

students = manager.filter(
    min_age=(min_age if min_age>0 else None),
    max_age=(max_age if max_age<200 else None),
    min_gpa=(min_gpa if min_gpa>0 else None),
    grade=(grade_filter if grade_filter.strip() else None)
)

# Convert to DataFrame for display
df = pd.DataFrame([s.to_dict() for s in students])
if df.empty:
    st.info("No students found.")
else:
    st.dataframe(df)

# --- Select student for update/delete ---
st.subheader("Update / Delete student")
all_students = manager.list_students()
options = {f"{s.name} — {s.id}": s.id for s in all_students}
selected_key = st.selectbox("Choose student", options=[""] + list(options.keys()))
if selected_key:
    student_id = options[selected_key]
    s = manager.find_by_id(student_id)
    if s:
        with st.form("update_student_form"):
            name2 = st.text_input("Name", value=s.name)
            age2 = st.number_input("Age", min_value=3, max_value=120, value=s.age)
            grade2 = st.text_input("Grade", value=s.grade)
            gpa2 = st.number_input("GPA / Score (0-100)", min_value=0.0, max_value=100.0, value=s.gpa, step=0.1)
            notes2 = st.text_area("Notes", value=s.notes)
            up = st.form_submit_button("Update student")
            del_btn = st.button("Delete student")
            if up:
                try:
                    updated = manager.update_student(student_id, {
                        "name": name2.strip(), "age": int(age2), "grade": grade2.strip(),
                        "gpa": float(gpa2), "notes": notes2.strip()
                    })
                    st.success(f"Updated {updated.name}")
                except Exception as e:
                    st.error(f"Update failed: {e}")
            if del_btn:
                if manager.delete_student(student_id):
                    st.success("Student deleted.")
                else:
                    st.error("Delete failed.")
