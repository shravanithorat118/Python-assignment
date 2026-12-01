
students = {}

def add_student():
    roll = input("Enter Roll Number: ")
    name = input("Enter Name: ")
    prn = input("Enter PRN: ")

    marks = []
    n = int(input("Enter Number of Subjects: "))

    for i in range(n):
        marks.append(float(input("Enter Marks: ")))

    students[roll] = [name, prn, marks]
    print("Student Added Successfully!")


def search_student():
    roll = input("Enter Roll Number: ")

    if roll in students:
        name, prn, marks = students[roll]
        total = sum(marks)
        avg = total / len(marks)

        if avg >= 80:
            grade = "A"
        elif avg >= 70:
            grade = "B"
        elif avg >= 60:
            grade = "C"
        else:
            grade = "F"

        print("\nName:", name)
        print("PRN:", prn)
        print("Total Marks:", total)
        print("Average:", avg)
        print("Percentage:", avg, "%")
        print("Grade:", grade)

    else:
        print("Student Not Found!")


while True:
    print("\n--- STUDENT MANAGEMENT SYSTEM ---")
    print("1. Add Student")
    print("2. Search Student")
    print("3. View All Students")
    print("4. Exit")

    choice = input("Enter Choice: ")

    if choice == "1":
        add_student()

    elif choice == "2":
        search_student()

    elif choice == "3":
        for roll in students:
            print("\nRoll Number:", roll)
            search_roll = students[roll]
            print("Name:", search_roll[0])
            print("PRN:", search_roll[1])

    elif choice == "4":
        print("Thank You!")
        break

    else:
        print("Invalid Choice!")
