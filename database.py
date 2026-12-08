"""SQLite helpers for the student record management app."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, TypedDict


DB_PATH = Path(__file__).resolve().with_name("student_records.db")


class Student(TypedDict):
    roll_no: int 
    student_name: str
    email: str
    group_name: str


@contextmanager
def _connection() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database() -> None:
    with _connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                roll_no INTEGER PRIMARY KEY CHECK (roll_no > 0),
                student_name TEXT NOT NULL
                    CHECK (length(trim(student_name)) > 0),
                email TEXT NOT NULL DEFAULT '',
                group_name TEXT NOT NULL DEFAULT ''
            )
            """
        )


def get_students(search_term: str = "") -> list[Student]:
    with _connection() as connection:
        if search_term.strip():
            pattern = f"%{search_term.strip()}%"
            rows = connection.execute(
                """
                SELECT roll_no, student_name, email, group_name
                FROM students
                WHERE CAST(roll_no AS TEXT) LIKE ?
                   OR student_name LIKE ?
                   OR email LIKE ?
                   OR group_name LIKE ?
                ORDER BY roll_no
                """,
                (pattern, pattern, pattern, pattern),
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT roll_no, student_name, email, group_name
                FROM students
                ORDER BY roll_no
                """
            ).fetchall()
    return [dict(row) for row in rows]


def create_student(
    roll_no: int, student_name: str, email: str = "", group_name: str = ""
) -> None:
    name = student_name.strip()
    if roll_no <= 0:
        raise ValueError("Roll number must be greater than zero.")
    if not name:
        raise ValueError("Student name is required.")

    with _connection() as connection:
        connection.execute(
            """
            INSERT INTO students (roll_no, student_name, email, group_name)
            VALUES (?, ?, ?, ?)
            """,
            (roll_no, name, email.strip(), group_name.strip()),
        )


def update_student(
    roll_no: int, student_name: str, email: str = "", group_name: str = ""
) -> bool:
    name = student_name.strip()
    if not name:
        raise ValueError("Student name is required.")

    with _connection() as connection:
        cursor = connection.execute(
            """
            UPDATE students
            SET student_name = ?, email = ?, group_name = ?
            WHERE roll_no = ?
            """,
            (name, email.strip(), group_name.strip(), roll_no),
        )
    return cursor.rowcount > 0


def delete_student(roll_no: int) -> bool:
    with _connection() as connection:
        cursor = connection.execute(
            "DELETE FROM students WHERE roll_no = ?",
            (roll_no,),
        )
    return cursor.rowcount > 0