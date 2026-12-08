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
total_students = len(students)
group_count = len(
    {
        student["group_name"].strip()
        for student in students
        if student["group_name"].strip()
    }
)
students_with_email = sum(bool(student["email"].strip()) for student in students)

st.html(
    """
    <style>
    .st-key-main_nav {
        padding: 0.45rem;
        border: 1px solid rgba(148, 191, 220, 0.18);
        border-radius: 18px;
        background: linear-gradient(150deg, rgba(33, 75, 110, 0.74), rgba(13, 39, 66, 0.88));
        box-shadow: 0 16px 30px rgba(2, 14, 30, 0.2), inset 0 1px 0 rgba(255,255,255,0.08);
    }
    .st-key-main_nav label {
        border-radius: 12px;
        transition: background-color 160ms ease, transform 160ms ease;
    }
    .st-key-main_nav label:hover {
        transform: translateX(2px);
        background: rgba(255,255,255,0.07);
    }
    .st-key-metric_students,
    .st-key-metric_groups,
    .st-key-metric_contacts {
        position: relative;
        overflow: hidden;
        min-height: 122px;
        padding: 0.45rem 0.7rem 0.2rem;
        border: 1px solid rgba(213, 226, 239, 0.95);
        border-radius: 20px;
        background: linear-gradient(145deg, #ffffff 8%, #f5faff 68%, #edf7f8 100%);
        box-shadow: 0 12px 26px rgba(30, 58, 89, 0.09), 0 3px 8px rgba(30, 58, 89, 0.04), inset 0 1px 0 #ffffff;
        transition: transform 180ms ease, box-shadow 180ms ease;
    }
    .st-key-metric_students::before,
    .st-key-metric_groups::before,
    .st-key-metric_contacts::before {
        position: absolute;
        top: 0;
        left: 18px;
        width: 52px;
        height: 3px;
        border-radius: 0 0 6px 6px;
        background: linear-gradient(90deg, #14b8a6, #38bdf8);
        content: "";
    }
    .st-key-metric_groups::before {
        background: linear-gradient(90deg, #6366f1, #38bdf8);
    }
    .st-key-metric_contacts::before {
        background: linear-gradient(90deg, #0f766e, #34d399);
    }
    .st-key-metric_students:hover,
    .st-key-metric_groups:hover,
    .st-key-metric_contacts:hover {
        transform: perspective(900px) translateY(-4px) rotateX(1deg);
        box-shadow: 0 19px 34px rgba(30, 58, 89, 0.14), 0 5px 12px rgba(30, 58, 89, 0.06), inset 0 1px 0 #ffffff;
    }
    .st-key-directory_panel,
    .st-key-form_panel,
    .st-key-delete_panel {
        padding: 1rem 1.15rem 0.65rem;
        border: 1px solid #dce6f0;
        border-radius: 22px;
        background: linear-gradient(155deg, #ffffff 0%, #fbfdff 72%, #f1f8fb 100%);
        box-shadow: 0 16px 36px rgba(28, 51, 79, 0.09), 0 3px 9px rgba(28, 51, 79, 0.04), inset 0 1px 0 #ffffff;
    }
    @media (prefers-reduced-motion: reduce) {
        .st-key-main_nav label,
        .st-key-metric_students,
        .st-key-metric_groups,
        .st-key-metric_contacts {
            transition: none;
        }
        .st-key-main_nav label:hover,
        .st-key-metric_students:hover,
        .st-key-metric_groups:hover,
        .st-key-metric_contacts:hover {
            transform: none;
        }
    }
    </style>
    """
)

with st.sidebar:
    st.title("CampusHub", icon=":material/school:")
    st.caption("STUDENT SUCCESS, SIMPLIFIED")
    st.space("medium")
    st.subheader("Your workspace")
    page = st.radio(
        "Choose a page",
        ["Overview", "Add student", "Edit student", "Delete student"],
        key="main_nav",
        label_visibility="collapsed",
    )
    st.space("stretch")
    st.badge("Local student database", icon=":material/lock:", color="blue")
    st.caption("Your records stay on this device.")

st.html(
    f"""
    <style>
    .campushub-hero {{
        position: relative;
        display: grid;
        grid-template-columns: minmax(0, 1.25fr) minmax(150px, 0.75fr);
        align-items: center;
        min-height: 215px;
        gap: 0.8rem;
        overflow: hidden;
        padding: clamp(1.5rem, 3.2vw, 2.65rem);
        border: 1px solid rgba(255,255,255,0.28);
        border-radius: 28px;
        color: #f7fbff;
        background:
            radial-gradient(ellipse at 82% 10%, rgba(94,234,212,0.36), transparent 34%),
            radial-gradient(ellipse at 10% 110%, rgba(56,189,248,0.24), transparent 40%),
            linear-gradient(118deg, #10243f 0%, #123e5b 48%, #087e83 100%);
        box-shadow: 0 26px 52px rgba(17, 47, 76, 0.22), 0 8px 18px rgba(17,47,76,0.11), inset 0 1px 0 rgba(255,255,255,0.22);
        transform: perspective(1400px) rotateX(0.7deg);
        transition: transform 220ms ease, box-shadow 220ms ease;
        isolation: isolate;
    }}
    .campushub-hero::before {{
        position: absolute;
        z-index: -1;
        inset: 0;
        background-image: linear-gradient(rgba(255,255,255,0.045) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.045) 1px, transparent 1px);
        background-size: 34px 34px;
        mask-image: linear-gradient(110deg, transparent 12%, #000 100%);
        content: "";
    }}
    .campushub-hero:hover {{
        transform: perspective(1400px) translateY(-3px) rotateX(0.7deg);
        box-shadow: 0 32px 60px rgba(17, 47, 76, 0.27), 0 10px 22px rgba(17,47,76,0.13), inset 0 1px 0 rgba(255,255,255,0.25);
    }}
    .campushub-hero-copy {{
        position: relative;
        z-index: 1;
        max-width: 650px;
    }}
    .campushub-eyebrow {{
        display: inline-flex;
        align-items: center;
        gap: 0.55rem;
        margin-bottom: 0.8rem;
        color: #a7f3e7;
        font: 700 0.72rem/1.2 system-ui, sans-serif;
        letter-spacing: 0.14em;
        text-transform: uppercase;
    }}
    .campushub-eyebrow-dot {{
        width: 8px;
        height: 8px;
        border: 2px solid rgba(167,243,231,0.8);
        border-radius: 50%;
        background: #5eead4;
        box-shadow: 0 0 14px rgba(94,234,212,0.8);
    }}
    .campushub-hero h1 {{
        margin: 0;
        color: #ffffff;
        font: 750 clamp(1.7rem, 3vw, 2.3rem)/1.12 system-ui, sans-serif;
        letter-spacing: -0.045em;
    }}
    .campushub-hero h1 span {{
        color: #99f6e4;
    }}
    .campushub-hero-copy p {{
        max-width: 430px;
        margin: 0.8rem 0 0;
        color: #d3e6f0;
        font: 400 0.92rem/1.55 system-ui, sans-serif;
    }}
    .campushub-hero-note {{
        display: flex;
        align-items: center;
        gap: 0.45rem;
        margin-top: 1rem;
        color: #c4dbe6;
        font: 550 0.78rem/1.4 system-ui, sans-serif;
    }}
    .campushub-hero-note svg {{
        width: 16px;
        height: 16px;
        color: #6ee7c7;
    }}
    .campushub-hero-art {{
        position: relative;
        display: grid;
        min-height: 155px;
        place-items: center;
        perspective: 900px;
    }}
    .campushub-orbit {{
        position: absolute;
        width: 175px;
        height: 175px;
        border: 1px solid rgba(219,250,255,0.2);
        border-radius: 50%;
        box-shadow: 0 0 0 16px rgba(255,255,255,0.035), 0 0 0 34px rgba(255,255,255,0.025);
    }}
    .campushub-glass-card {{
        position: relative;
        box-sizing: border-box;
        width: 100%;
        max-width: 230px;
        padding: 0.9rem 0.95rem 1rem;
        border: 1px solid rgba(235,252,255,0.35);
        border-radius: 20px;
        background: linear-gradient(145deg, rgba(255,255,255,0.2), rgba(230,250,255,0.08));
        box-shadow: 0 26px 44px rgba(2,20,37,0.28), inset 0 1px 0 rgba(255,255,255,0.35), inset 0 -12px 26px rgba(16,185,173,0.08);
        backdrop-filter: blur(14px);
        transform: rotateY(-10deg) rotateX(5deg);
    }}
    .campushub-card-label {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        color: #d8f6f2;
        font: 700 0.67rem/1.2 system-ui, sans-serif;
        letter-spacing: 0.11em;
    }}
    .campushub-card-label span:last-child {{
        padding: 0.32rem 0.5rem;
        border: 1px solid rgba(167,243,231,0.35);
        border-radius: 999px;
        background: rgba(15,118,110,0.24);
        color: #a7f3e7;
        font-size: 0.58rem;
        letter-spacing: 0.08em;
    }}
    .campushub-card-count {{
        display: flex;
        align-items: baseline;
        gap: 0.55rem;
        margin-top: 0.8rem;
    }}
    .campushub-card-count strong {{
        color: #ffffff;
        font: 750 2.6rem/1 system-ui, sans-serif;
        letter-spacing: -0.06em;
    }}
    .campushub-card-count span {{
        color: #d3e6f0;
        font: 500 0.83rem/1.4 system-ui, sans-serif;
    }}
    .campushub-card-rule {{
        height: 1px;
        margin: 0.8rem 0;
        background: linear-gradient(90deg, rgba(255,255,255,0.35), rgba(255,255,255,0.03));
    }}
    .campushub-card-foot {{
        display: flex;
        align-items: center;
        gap: 0.55rem;
        color: #d5e8ee;
        font: 500 0.75rem/1.3 system-ui, sans-serif;
    }}
    .campushub-card-icon {{
        display: grid;
        width: 27px;
        height: 27px;
        place-items: center;
        border: 1px solid rgba(167,243,231,0.26);
        border-radius: 9px;
        background: rgba(94,234,212,0.14);
        color: #99f6e4;
        font-size: 0.9rem;
    }}
    .campushub-card-icon svg {{
        width: 15px;
        height: 15px;
    }}
    @media (max-width: 720px) {{
        .campushub-hero {{
            grid-template-columns: 1fr;
            min-height: auto;
        }}
        .campushub-hero-art {{
            display: none;
        }}
    }}
    @media (prefers-reduced-motion: reduce) {{
        .campushub-hero {{
            transition: none;
            transform: none;
        }}
        .campushub-hero:hover {{
            transform: none;
        }}
    }}
    </style>
    <section class="campushub-hero" aria-label="CampusHub student workspace">
        <div class="campushub-hero-copy">
            <div class="campushub-eyebrow"><span class="campushub-eyebrow-dot"></span>CampusHub · Student success, simplified</div>
            <h1>Student records,<br><span>made simple.</span></h1>
            <p>Manage every student profile from one calm, organized workspace.</p>
            <div class="campushub-hero-note">
                <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3.5 19 6v5.5c0 4.5-2.9 7.5-7 9-4.1-1.5-7-4.5-7-9V6l7-2.5Z" stroke="currentColor" stroke-width="1.7"/><path d="m9 12 2 2 4-4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>
                Local, simple, and ready for your next update
            </div>
        </div>
        <div class="campushub-hero-art" aria-hidden="true">
            <div class="campushub-orbit"></div>
            <div class="campushub-glass-card">
                <div class="campushub-card-label"><span>CAMPUS OVERVIEW</span><span>LOCAL</span></div>
                <div class="campushub-card-count"><strong>{total_students:,}</strong><span>student<br>records</span></div>
                <div class="campushub-card-rule"></div>
                <div class="campushub-card-foot"><span class="campushub-card-icon"><svg viewBox="0 0 24 24" fill="none"><path d="M12 3.5 14.4 9.6 20.5 12 14.4 14.4 12 20.5 9.6 14.4 3.5 12 9.6 9.6 12 3.5Z" fill="currentColor"/></svg></span>One organized student directory</div>
            </div>
        </div>
    </section>
    """
)

flash_success = st.session_state.pop("flash_success", None)
if flash_success:
    st.success(flash_success)

total_col, group_col, contact_col = st.columns(3)
with total_col.container(key="metric_students"):
    st.metric("Student records", total_students)
with group_col.container(key="metric_groups"):
    st.metric("Groups represented", group_count)
with contact_col.container(key="metric_contacts"):
    st.metric("Email contacts", students_with_email)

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

    with st.container(key="directory_panel"):
        if matching_students:
            display_students = [
                {
                    "Roll number": student["roll_no"],
                    "Student name": student["student_name"],
                    "Email address": student["email"] or "—",
                    "Group / class": student["group_name"] or "—",
                }
                for student in matching_students
            ]
            st.dataframe(
                display_students,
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

    with st.container(key="form_panel"):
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

        with st.container(key="form_panel"):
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

        with st.container(key="delete_panel"):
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
