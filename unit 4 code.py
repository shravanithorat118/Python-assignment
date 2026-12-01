
import os
import json
import csv
from datetime import datetime

# File paths
DATA_DIR = "data"
REPORT_DIR = "reports"

JSON_FILE = DATA_DIR + "/students.json"
CSV_FILE = DATA_DIR + "/students_summary.csv"
ATTENDANCE_FILE = DATA_DIR + "/attendance_log.csv"

SUBJECTS = ["Mathematics", "Science", "English"]


# Create folders
def create_folders():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(REPORT_DIR, exist_ok=True)


# Calculate average
def calculate_average(marks):
    return round(sum(marks.values()) / len(marks), 2)


# Calculate grade
def calculate_grade(avg):
    if avg >= 90:
        return "A+"
    elif avg >= 80:
        return "A"
    elif avg >= 70:
        return "B"
    elif avg >= 60:
        return "C"
    elif avg >= 50:
        return "D"
    return "F"


# Load JSON data
def load_data():
    create_folders()

    if not os.path.exists(JSON_FILE):
        return []

    try:
        with open(JSON_FILE, "r") as file:
            data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("Invalid database format")
            return data

    except (json.JSONDecodeError, ValueError, OSError) as e:
        print("File error:", e)

        if os.path.exists(JSON_FILE):
            os.replace(JSON_FILE, JSON_FILE + ".corrupt.bak")

        return []


# Save JSON and CSV data
def save_data(records):
    create_folders()

    try:
        with open(JSON_FILE, "w") as file:
            json.dump(records, file, indent=4)

        with open(CSV_FILE, "w", newline="") as file:
            writer = csv.writer(file)

            writer.writerow([
                "Roll_No", "Name", "Course",
                "Mathematics", "Science", "English",
                "Total", "Average", "Grade", "Attendance"
            ])

            for s in records:
                marks = s["marks"]

                writer.writerow([
                    s["roll_no"], s["name"], s["course"],
                    marks["Mathematics"], marks["Science"],
                    marks["English"], sum(marks.values()),
                    s["average"], s["grade"], s["attendance"]
                ])

        with open(ATTENDANCE_FILE, "w", newline="") as file:
            writer = csv.writer(file)

            writer.writerow([
                "Roll_No", "Name", "Attended",
                "Total_Classes", "Attendance", "Eligibility"
            ])

            for s in records:
                status = "Eligible" if s["attendance"] >= 75 else "Not Eligible"

                writer.writerow([
                    s["roll_no"], s["name"],
                    s["classes_attended"], s["total_classes"],
                    s["attendance"], status
                ])

        return True

    except (OSError, PermissionError) as e:
        print("Saving error:", e)
        return False


# Input validation
def get_int(message, minimum=1, maximum=99999):
    while True:
        try:
            value = int(input(message))

            if minimum <= value <= maximum:
                return value

            print("Enter a valid number.")

        except ValueError:
            print("Please enter a whole number.")


def get_marks(message):
    while True:
        try:
            marks = float(input(message))

            if 0 <= marks <= 100:
                return marks

            print("Marks must be between 0 and 100.")

        except ValueError:
            print("Enter valid numeric marks.")


# Add student
def add_student(records):
    roll = get_int("Enter Roll Number: ")

    if any(s["roll_no"] == roll for s in records):
        print("Roll Number already exists!")
        return

    name = input("Enter Student Name: ").strip()

    if not name or not all(p.isalpha() for p in name.split()):
        print("Enter a valid name using alphabetic characters.")
        return

    course = input("Enter Course: ").strip() or "General"

    marks = {}

    for subject in SUBJECTS:
        marks[subject] = get_marks("Enter " + subject + " Marks: ")

    total = get_int("Enter Total Classes: ", 1, 500)
    attended = get_int("Enter Classes Attended: ", 0, total)

    attendance = round((attended / total) * 100, 2)
    average = calculate_average(marks)
    grade = calculate_grade(average)

    student = {
        "roll_no": roll,
        "name": name,
        "course": course,
        "marks": marks,
        "average": average,
        "grade": grade,
        "classes_attended": attended,
        "total_classes": total,
        "attendance": attendance
    }

    records.append(student)

    if save_data(records):
        print("Student added successfully!")


# Search student
def search_student(records):
    query = input("Enter Roll Number or Name: ").strip().lower()

    found = [
        s for s in records
        if str(s["roll_no"]) == query
        or query in s["name"].lower()
    ]

    if not found:
        print("Student not found!")
        return

    for s in found:
        display_student(s)


# Display student
def display_student(s):
    print("\n---------- STUDENT DETAILS ----------")
    print("Roll Number:", s["roll_no"])
    print("Name:", s["name"])
    print("Course:", s["course"])

    for subject, marks in s["marks"].items():
        print(subject + ":", marks)

    print("Average:", s["average"])
    print("Grade:", s["grade"])
    print("Attendance:", s["attendance"], "%")

    if s["attendance"] >= 75:
        print("Eligibility: Eligible")
    else:
        print("Eligibility: Not Eligible")

    print("-------------------------------------")


# Update student
def update_student(records):
    roll = get_int("Enter Roll Number: ")

    student = next(
        (s for s in records if s["roll_no"] == roll), None
    )

    if not student:
        print("Student not found!")
        return

    print("1. Update Name")
    print("2. Update Marks")
    print("3. Update Attendance")

    choice = input("Enter choice: ")

    if choice == "1":
        name = input("Enter New Name: ").strip()

        if name and all(p.isalpha() for p in name.split()):
            student["name"] = name
        else:
            print("Invalid name!")
            return

    elif choice == "2":
        marks = {}

        for subject in SUBJECTS:
            marks[subject] = get_marks("Enter " + subject + " Marks: ")

        student["marks"] = marks
        student["average"] = calculate_average(marks)
        student["grade"] = calculate_grade(student["average"])

    elif choice == "3":
        total = get_int("Enter Total Classes: ", 1, 500)
        attended = get_int("Enter Classes Attended: ", 0, total)

        student["total_classes"] = total
        student["classes_attended"] = attended
        student["attendance"] = round((attended / total) * 100, 2)

    else:
        print("Invalid choice!")
        return

    save_data(records)
    print("Student updated successfully!")


# Delete student
def delete_student(records):
    roll = get_int("Enter Roll Number: ")

    student = next(
        (s for s in records if s["roll_no"] == roll), None
    )

    if not student:
        print("Student not found!")
        return

    confirm = input("Are you sure you want to delete? (Y/N): ")

    if confirm.upper() == "Y":
        records.remove(student)
        save_data(records)
        print("Student deleted successfully!")


# Generate reports
def generate_report(records):
    if not records:
        print("No student records available.")
        return

    print("1. Individual Report Card")
    print("2. Class Merit List")

    choice = input("Enter choice: ")

    if choice == "1":
        roll = get_int("Enter Roll Number: ")

        student = next(
            (s for s in records if s["roll_no"] == roll), None
        )

        if not student:
            print("Student not found!")
            return

        marks = student["marks"]
        values = list(marks.values())

        report = [
            "=" * 45,
            "       STUDENT REPORT CARD",
            "=" * 45,
            "Date: " + datetime.now().strftime("%d-%m-%Y"),
            "Roll Number: " + str(student["roll_no"]),
            "Name: " + student["name"],
            "Course: " + student["course"],
            "-" * 45
        ]

        for subject, score in marks.items():
            report.append(subject + ": " + str(score))

        report += [
            "-" * 45,
            "Total Marks: " + str(sum(values)),
            "Highest Marks: " + str(max(values)),
            "Lowest Marks: " + str(min(values)),
            "Average: " + str(student["average"]),
            "Grade: " + student["grade"],
            "Attendance: " + str(student["attendance"]) + "%",
            "=" * 45
        ]

        content = "\n".join(report)

        path = REPORT_DIR + "/report_" + str(roll) + ".txt"

        with open(path, "w") as file:
            file.write(content)

        print(content)
        print("Report saved:", path)

    elif choice == "2":
        ranked = sorted(
            records,
            key=lambda s: s["average"],
            reverse=True
        )

        lines = ["CLASS MERIT LIST", "=" * 45]

        for rank, s in enumerate(ranked, 1):
            lines.append(
                f"{rank}. {s['name']} | Roll: {s['roll_no']} "
                f"| Average: {s['average']} | Grade: {s['grade']}"
            )

        content = "\n".join(lines)

        path = REPORT_DIR + "/class_merit_list.txt"

        with open(path, "w") as file:
            file.write(content)

        print(content)
        print("Merit list saved:", path)

    else:
        print("Invalid choice!")


# Main program
def main():
    records = load_data()

    print("SRAMS v3.0")
    print("Loaded", len(records), "student records.")

    while True:
        print("""
====================================
 STUDENT RECORD MANAGEMENT SYSTEM
====================================
1. Add Student
2. Search Student
3. Update Student
4. Delete Student
5. Display All Students
6. Generate Report
7. Save and Exit
====================================
""")

        try:
            choice = input("Enter Your Choice: ").strip()

            if choice == "1":
                add_student(records)

            elif choice == "2":
                search_student(records)

            elif choice == "3":
                update_student(records)

            elif choice == "4":
                delete_student(records)

            elif choice == "5":
                for student in records:
                    display_student(student)

            elif choice == "6":
                generate_report(records)

            elif choice == "7":
                save_data(records)
                print("Data saved successfully. Goodbye!")
                break

            else:
                print("Invalid choice! Select 1 to 7.")

        except KeyboardInterrupt:
            save_data(records)
            print("\nProgram closed safely.")
            break

        except Exception as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
