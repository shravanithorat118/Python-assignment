
import json
import os

FILE_NAME = "students.json"


# Load student records
def load_students():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r") as file:
            return json.load(file)
    return []


# Save student records
def save_students(students):
    with open(FILE_NAME, "w") as file:
        json.dump(students, file, indent=4)


# Calculate grade
def calculate_grade(average):
    if average >= 80:
        return "A"
    elif average >= 70:
        return "B"
    elif average >= 60:
        return "C"
    else:
        return "F"


# Add student
def add_student(students):
    print("\n========== ADD STUDENT ==========")

    roll = input("Enter Roll Number: ")
    prn = input("Enter PRN: ")

    # Check duplicate records
    for student in students:
        if student["roll"] == roll or student["prn"] == prn:
            print("Student with this Roll Number or PRN already exists!")
            return

    name = input("Enter Student Name: ")
    student_class = input("Enter Class: ")
    division = input("Enter Division: ")

    try:
        n = int(input("Enter Number of Subjects: "))

        if n <= 0:
            print("Number of subjects must be greater than zero.")
            return

    except ValueError:
        print("Please enter a valid number.")
        return

    subjects = {}

    for i in range(n):
        subject = input(f"Enter Subject {i + 1} Name: ")

        if subject in subjects:
            print("Subject already entered. Try again.")
            return

        try:
            marks = float(input(f"Enter marks in {subject} (out of 100): "))

            if marks < 0 or marks > 100:
                print("Marks must be between 0 and 100.")
                return

        except ValueError:
            print("Invalid marks entered.")
            return

        subjects[subject] = marks

    total = sum(subjects.values())
    average = total / n
    percentage = (total / (n * 100)) * 100
    grade = calculate_grade(average)

    student = {
        "roll": roll,
        "prn": prn,
        "name": name,
        "class": student_class,
        "division": division,
        "subjects": subjects,
        "total": total,
        "average": average,
        "percentage": percentage,
        "grade": grade
    }

    students.append(student)
    save_students(students)

    print("\nStudent Added Successfully!")


# Display student details
def display_student(student):
    print("\n========== STUDENT DETAILS ==========")

    print("Roll Number :", student["roll"])
    print("PRN         :", student["prn"])
    print("Name        :", student["name"])
    print("Class       :", student["class"])
    print("Division    :", student["division"])

    print("\nSubject-wise Marks:")

    for subject, marks in student["subjects"].items():
        print(f"{subject}: {marks}/100")

    print("------------------------------------")
    print("Total Marks :", student["total"])
    print("Average     :", round(student["average"], 2))
    print("Percentage  :", round(student["percentage"], 2), "%")
    print("Grade       :", student["grade"])
    print("====================================")


# Search student
def search_student(students):
    print("\n========== SEARCH STUDENT ==========")

    search = input("Enter Roll Number or PRN: ")

    for student in students:
        if student["roll"] == search or student["prn"] == search:
            display_student(student)
            return

    print("Student Not Found!")


# View all students
def view_students(students):
    print("\n========== ALL STUDENT RECORDS ==========")

    if not students:
        print("No Student Records Available.")
        return

    for student in students:
        display_student(student)


# Main menu
def main():
    students = load_students()

    while True:
        print("\n")
        print("==========================================")
        print(" STUDENT RECORD AND ACADEMIC MANAGEMENT")
        print("==========================================")
        print("1. Add Student")
        print("2. Search Student")
        print("3. View Student Details")
        print("4. Calculate Academic Result")
        print("5. Exit")
        print("==========================================")

        choice = input("Enter Your Choice: ")

        if choice == "1":
            add_student(students)

        elif choice == "2":
            search_student(students)

        elif choice == "3":
            view_students(students)

        elif choice == "4":
            search_student(students)

        elif choice == "5":
            print("\nThank You for Using Student Management System!")
            print("Program Exited Successfully.")
            break

        else:
            print("Invalid Choice! Please Try Again.")


# Run program
if __name__ == "__main__":
    main()
