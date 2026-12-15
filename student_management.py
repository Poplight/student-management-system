"""
Student Management System with Database and Report Generation
----------------------------------------------------------------
Single file version - database, report generation, and menu
ellam idhe file la irukku, easy-a copy paste pannalam.

Run panna:
    pip install fpdf2
    python3 student_management.py
"""

import sqlite3
from fpdf import FPDF

DB_NAME = "students.db"


# ===================== DATABASE FUNCTIONS =====================

def get_connection():
    return sqlite3.connect(DB_NAME)


def create_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_no TEXT NOT NULL UNIQUE,
            student_class TEXT NOT NULL,
            age INTEGER,
            marks REAL,
            attendance REAL
        )
    """)
    conn.commit()
    conn.close()


def add_student(name, roll_no, student_class, age, marks, attendance):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO students (name, roll_no, student_class, age, marks, attendance)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, roll_no, student_class, age, marks, attendance))
        conn.commit()
        print("✅ Student added successfully!")
    except sqlite3.IntegrityError:
        print("❌ Error: Roll number already exists!")
    finally:
        conn.close()


def view_all_students():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_student_by_roll(roll_no):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE roll_no = ?", (roll_no,))
    row = cursor.fetchone()
    conn.close()
    return row


def update_student(roll_no, name=None, student_class=None, age=None, marks=None, attendance=None):
    student = get_student_by_roll(roll_no)
    if not student:
        print("❌ Student not found!")
        return

    name = name if name else student[1]
    student_class = student_class if student_class else student[3]
    age = age if age else student[4]
    marks = marks if marks else student[5]
    attendance = attendance if attendance else student[6]

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE students
        SET name=?, student_class=?, age=?, marks=?, attendance=?
        WHERE roll_no=?
    """, (name, student_class, age, marks, attendance, roll_no))
    conn.commit()
    conn.close()
    print("✅ Student updated successfully!")


def delete_student(roll_no):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE roll_no = ?", (roll_no,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    if affected:
        print("✅ Student deleted successfully!")
    else:
        print("❌ Student not found!")


# ===================== REPORT FUNCTIONS =====================

def generate_student_report(roll_no):
    student = get_student_by_roll(roll_no)
    if not student:
        print("❌ Student not found!")
        return

    _id, name, roll, student_class, age, marks, attendance = student

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Student Report Card", ln=True, align="C")
    pdf.ln(10)

    pdf.set_font("Helvetica", "", 12)
    details = [
        ("Name", name),
        ("Roll No", roll),
        ("Class", student_class),
        ("Age", age),
        ("Marks", marks),
        ("Attendance (%)", attendance),
    ]
    for label, value in details:
        pdf.cell(60, 10, f"{label}:", border=0)
        pdf.cell(0, 10, f"{value}", ln=True)

    filename = f"report_{roll}.pdf"
    pdf.output(filename)
    print(f"✅ Report generated: {filename}")


def generate_class_summary_report():
    students = view_all_students()
    if not students:
        print("❌ No students found!")
        return

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Class Summary Report", ln=True, align="C")
    pdf.ln(5)

    pdf.set_font("Helvetica", "B", 10)
    headers = ["Name", "Roll No", "Class", "Age", "Marks", "Attendance"]
    widths = [40, 25, 25, 20, 25, 30]
    for h, w in zip(headers, widths):
        pdf.cell(w, 10, h, border=1)
    pdf.ln()

    pdf.set_font("Helvetica", "", 10)
    total_marks = 0
    for s in students:
        _id, name, roll, student_class, age, marks, attendance = s
        row = [name, roll, student_class, str(age), str(marks), str(attendance)]
        for val, w in zip(row, widths):
            pdf.cell(w, 10, val, border=1)
        pdf.ln()
        total_marks += marks or 0

    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 11)
    avg_marks = total_marks / len(students)
    pdf.cell(0, 10, f"Class Average Marks: {avg_marks:.2f}", ln=True)

    filename = "class_summary_report.pdf"
    pdf.output(filename)
    print(f"✅ Report generated: {filename}")


# ===================== MENU / MAIN PROGRAM =====================

def print_menu():
    print("\n===== STUDENT MANAGEMENT SYSTEM =====")
    print("1. Add Student")
    print("2. View All Students")
    print("3. Update Student")
    print("4. Delete Student")
    print("5. Generate Student Report (PDF)")
    print("6. Generate Class Summary Report (PDF)")
    print("7. Exit")


def handle_add():
    name = input("Enter Name: ")
    roll_no = input("Enter Roll No: ")
    student_class = input("Enter Class: ")
    age = int(input("Enter Age: "))
    marks = float(input("Enter Marks: "))
    attendance = float(input("Enter Attendance (%): "))
    add_student(name, roll_no, student_class, age, marks, attendance)


def handle_view():
    students = view_all_students()
    if not students:
        print("No students found.")
        return
    print(f"\n{'ID':<4}{'Name':<15}{'Roll No':<10}{'Class':<8}{'Age':<5}{'Marks':<8}{'Attendance':<10}")
    for s in students:
        print(f"{s[0]:<4}{s[1]:<15}{s[2]:<10}{s[3]:<8}{s[4]:<5}{s[5]:<8}{s[6]:<10}")


def handle_update():
    roll_no = input("Enter Roll No of student to update: ")
    print("Leave blank if you don't want to change a field.")
    name = input("New Name: ") or None
    student_class = input("New Class: ") or None
    age_input = input("New Age: ")
    marks_input = input("New Marks: ")
    attendance_input = input("New Attendance: ")

    age = int(age_input) if age_input else None
    marks = float(marks_input) if marks_input else None
    attendance = float(attendance_input) if attendance_input else None

    update_student(roll_no, name, student_class, age, marks, attendance)


def handle_delete():
    roll_no = input("Enter Roll No of student to delete: ")
    delete_student(roll_no)


def handle_student_report():
    roll_no = input("Enter Roll No: ")
    generate_student_report(roll_no)


def main():
    create_table()

    while True:
        print_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            handle_add()
        elif choice == "2":
            handle_view()
        elif choice == "3":
            handle_update()
        elif choice == "4":
            handle_delete()
        elif choice == "5":
            handle_student_report()
        elif choice == "6":
            generate_class_summary_report()
        elif choice == "7":
            print("Exiting... Bye!")
            break
        else:
            print("❌ Invalid choice, try again.")


if __name__ == "__main__":
    main()
