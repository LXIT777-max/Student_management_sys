import sqlite3

import streamlit as st

from database import (
    create_student,
    delete_student,
    get_students,
    initialize_database,
    update_student,
)


st.set_page_config(
    page_title="CampusHub | Student records",
    page_icon=":material/school:",
    layout="wide",
)
initialize_database()
students = get_students()

with st.sidebar:
    st.title("CampusHub", icon=":material/school:")
    st.caption("STUDENT INFORMATION SYSTEM")
    st.write("")
    st.subheader("Workspace")
    page = st.radio(
        "Choose a page",
        ["Overview", "Add student", "Edit student", "Delete student"],
        key="main_nav",
        label_visibility="collapsed",
    )
    st.caption("Student details are stored locally.")

st.title("Student records", icon=":material/assignment_ind:")
st.caption("A clear, simple workspace for your student information.")

flash_success = st.session_state.pop("flash_success", None)
if flash_success:
    st.success(flash_success)

total_students = len(students)
group_count = len(
    {student["group_name"].strip() for student in students if student["group_name"].strip()}
)
students_with_email = sum(bool(student["email"].strip()) for student in students)

total_col, group_col, contact_col = st.columns(3)
total_col.metric("Students", total_students, border=True)
group_col.metric("Groups", group_count, border=True)
contact_col.metric("Emails on file", students_with_email, border=True)

st.space("small")

if page == "Overview":
    st.subheader("Student directory", icon=":material/groups:")
    st.caption("Search and browse the students currently in your records.")

    search_term = st.text_input(
        "Search students",
        placeholder="Search by roll number, name, email, or group",
        icon=":material/search:",
    )
    matching_students = get_students(search_term)

    with st.container(border=True):
        if matching_students:
            st.dataframe(
                matching_students,
                hide_index=True,
                alt="Student directory with roll number, name, email, and group",
            )
            st.caption(
                f"Showing {len(matching_students)} of {total_students} student(s)"
            )
        else:
            st.info(
                "No students found. Try a different search or add a new student.",
                icon=":material/person_search:",
            )

elif page == "Add student":
    st.subheader("Add a student", icon=":material/person_add:")
    st.caption("Enter the student's details below. A roll number is required and must be unique.")

    with st.container(border=True):
        with st.form("add_student_form", clear_on_submit=True):
            roll_col, name_col = st.columns(2)
            roll_no = roll_col.number_input(
                "Roll number",
                min_value=1,
                value=None,
                step=1,
                format="%d",
                placeholder="e.g. 2024001",
                key="new_roll_no",
            )
            student_name = name_col.text_input(
                "Student name",
                placeholder="e.g. Alex Morgan",
                key="new_student_name",
            )

            email_col, group_col = st.columns(2)
            email = email_col.text_input(
                "Email address",
                placeholder="name@school.edu",
                key="new_email",
            )
            group_name = group_col.text_input(
                "Group or class",
                placeholder="e.g. Computer science",
                key="new_group",
            )
            submitted = st.form_submit_button(
                "Save student record",
                type="primary",
                icon=":material/person_add:",
                width="stretch",
            )

    if submitted:
        if roll_no is None:
            st.error("Enter a roll number.")
        elif not student_name.strip():
            st.error("Enter the student's name.")
        else:
            try:
                create_student(int(roll_no), student_name, email, group_name)
            except sqlite3.IntegrityError:
                st.error(f"Roll number {int(roll_no)} is already in use.")
            else:
                st.session_state["flash_success"] = (
                    f"{student_name.strip()} was added to the directory."
                )
                st.rerun()

elif page == "Edit student":
    st.subheader("Edit a student", icon=":material/edit:")
    st.caption("Choose a student, update their details, and save your changes.")

    if not students:
        st.info("There are no student records to edit yet.", icon=":material/info:")
    else:
        selected_roll_no = st.selectbox(
            "Select a student",
            [student["roll_no"] for student in students],
            format_func=lambda roll_no: next(
                f"{roll_no} - {student['student_name']}"
                for student in students
                if student["roll_no"] == roll_no
            ),
            key="edit_student_roll",
        )
        selected = next(
            student for student in students if student["roll_no"] == selected_roll_no
        )

        with st.container(border=True):
            st.caption(f"Editing roll number {selected['roll_no']}")
            with st.form(f"edit_student_form_{selected['roll_no']}"):
                name_col, email_col = st.columns(2)
                student_name = name_col.text_input(
                    "Student name",
                    value=selected["student_name"],
                    key=f"edit_name_{selected['roll_no']}",
                )
                email = email_col.text_input(
                    "Email address",
                    value=selected["email"],
                    key=f"edit_email_{selected['roll_no']}",
                )
                group_name = st.text_input(
                    "Group or class",
                    value=selected["group_name"],
                    key=f"edit_group_{selected['roll_no']}",
                )
                submitted = st.form_submit_button(
                    "Save changes",
                    type="primary",
                    icon=":material/save:",
                )

        if submitted:
            if not student_name.strip():
                st.error("Enter the student's name.")
            elif update_student(
                selected["roll_no"], student_name, email, group_name
            ):
                st.session_state["flash_success"] = "Student record updated."
                st.rerun()
            else:
                st.warning("That student record no longer exists.")

elif page == "Delete student":
    st.subheader("Remove a student", icon=":material/person_remove:")
    st.caption("Select the record to remove. Deletion cannot be undone.")

    if not students:
        st.info("There are no student records to remove.", icon=":material/info:")
    else:
        selected_roll_no = st.selectbox(
            "Select a student",
            [student["roll_no"] for student in students],
            format_func=lambda roll_no: next(
                f"{roll_no} - {student['student_name']}"
                for student in students
                if student["roll_no"] == roll_no
            ),
            key="delete_student_roll",
        )
        selected = next(
            student for student in students if student["roll_no"] == selected_roll_no
        )

        with st.container(border=True):
            st.markdown(f"**{selected['student_name']}**")
            st.caption(
                f"Roll number {selected['roll_no']} · "
                f"{selected['email'] or 'No email'} · "
                f"{selected['group_name'] or 'No group'}"
            )
            with st.form(f"delete_student_form_{selected['roll_no']}"):
                confirmed = st.checkbox(
                    "I understand this student record will be permanently deleted."
                )
                submitted = st.form_submit_button(
                    "Delete student record",
                    type="primary",
                    icon=":material/delete:",
                )

        if submitted:
            if not confirmed:
                st.error("Confirm the deletion before continuing.")
            elif delete_student(selected["roll_no"]):
                st.session_state["flash_success"] = "Student record deleted."
                st.rerun()
            else:
                st.warning("That student record no longer exists.")
