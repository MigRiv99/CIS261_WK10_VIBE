#Miguel Rivera
#CIS261
#WK10 VIBE Coding

#!/usr/bin/env python3
from dataclasses import dataclass
from typing import Dict, List, Optional

DATA_FILE = "student_grades.txt"


@dataclass
class Student:
    name: str
    id: str
    test1: float
    test2: float
    test3: float

    @property
    def average(self) -> float:
        return round((self.test1 + self.test2 + self.test3) / 3.0, 2)

    @property
    def grade(self) -> str:
        avg = self.average
        if avg >= 90:
            return "A"
        if avg >= 80:
            return "B"
        if avg >= 70:
            return "C"
        if avg >= 60:
            return "D"
        return "F"

    def to_pipe_line(self) -> str:
        return (
            f"{self.name}|{self.id}|{self.test1:.2f}|{self.test2:.2f}|{self.test3:.2f}|"
            f"{self.average:.2f}|{self.grade}"
        )

    @staticmethod
    def from_pipe_line(line: str) -> 'Student':
        parts = line.strip().split("|")
        if len(parts) != 7:
            raise ValueError("Invalid record format")
        name, sid, t1, t2, t3, _, _ = parts
        return Student(
            name=name,
            id=sid,
            test1=float(t1),
            test2=float(t2),
            test3=float(t3)
        )


class StudentRecords:
    def __init__(self):
        self.students: Dict[str, Student] = {}

    def add_student(
        self,
        name: str,
        sid: str,
        test1: float,
        test2: float,
        test3: float,
    ) -> Student:
        if sid in self.students:
            raise KeyError(f"Student ID '{sid}' already exists.")
        student = Student(name=name, id=sid, test1=test1, test2=test2, test3=test3)
        self.students[sid] = student
        return student

    def set_score(self, sid: str, test_number: int, score: float) -> None:
        if sid not in self.students:
            raise KeyError(f"Student ID '{sid}' not found.")
        if score < 0 or score > 100:
            raise ValueError("Score must be between 0 and 100.")
        student = self.students[sid]
        if test_number == 1:
            student.test1 = score
        elif test_number == 2:
            student.test2 = score
        elif test_number == 3:
            student.test3 = score
        else:
            raise ValueError("Test number must be 1, 2, or 3.")

    def list_students(self) -> List[Student]:
        return list(self.students.values())

    def search_by_name(self, query: str) -> List[Student]:
        query_lower = query.lower()
        return [
            student
            for student in self.students.values()
            if query_lower in student.name.lower()
        ]

    def class_stats(self) -> Dict[str, Optional[float]]:
        averages = [student.average for student in self.students.values()]
        if not averages:
            return {"highest": None, "lowest": None, "class_average": None}
        return {
            "highest": round(max(averages), 2),
            "lowest": round(min(averages), 2),
            "class_average": round(sum(averages) / len(averages), 2),
        }

    def save(self, filename: str = DATA_FILE) -> None:
        try:
            with open(filename, "w", encoding="utf-8") as file:
                for student in self.students.values():
                    file.write(student.to_pipe_line() + "\n")
        except OSError as exc:
            raise OSError(f"Could not save records to {filename}: {exc}") from exc

    def load(self, filename: str = DATA_FILE) -> None:
        self.students = {}
        try:
            with open(filename, "r", encoding="utf-8") as file:
                for line in file:
                    if line.strip():
                        student = Student.from_pipe_line(line)
                        self.students[student.id] = student
        except FileNotFoundError:
            # No file is okay on first run
            return
        except OSError as exc:
            raise OSError(f"Could not load records from {filename}: {exc}") from exc
        except ValueError as exc:
            raise ValueError(f"Failed to parse {filename}: {exc}") from exc


def format_score(score: Optional[float]) -> str:
    return "" if score is None else f"{score:.2f}"


def print_table(students: List[Student]) -> None:
    if not students:
        print("No students found.")
        return
    headers = ["Name", "ID", "Test1", "Test2", "Test3", "Average", "Grade"]
    rows = []
    for student in students:
        rows.append([
            student.name,
            student.id,
            format_score(student.test1),
            format_score(student.test2),
            format_score(student.test3),
            format_score(student.average),
            student.grade,
        ])
    widths = [max(len(str(value)) for value in column) for column in zip(headers, *rows)]
    row_format = "  ".join("{:<%d}" % width for width in widths)
    print(row_format.format(*headers))
    print("-" * (sum(widths) + 2 * (len(widths) - 1)))
    for row in rows:
        print(row_format.format(*row))


def print_menu() -> None:
    print("\nSTUDENT GRADE CALCULATOR")
    print("=======================================================")
    print("1. Add New Student")
    print("2. Display All Students")
    print("3. Search Student by Name")
    print("4. View Class Statistics")
    print("5. Save and Exit (or press ESC)")
    print("=======================================================")


def prompt_float(prompt: str) -> float:
    while True:
        value = input(prompt).strip()
        try:
            score = float(value)
            if score < 0 or score > 100:
                raise ValueError
            return score
        except ValueError:
            print("Please enter a valid score between 0 and 100.")


def prompt_non_empty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be blank.")


def add_students(records: StudentRecords) -> None:
    while True:
        print("\nAdd New Student")
        name = prompt_non_empty("Student name: ")
        sid = prompt_non_empty("Student ID: ")
        test1 = prompt_float("Test 1 score: ")
        test2 = prompt_float("Test 2 score: ")
        test3 = prompt_float("Test 3 score: ")
        try:
            student = records.add_student(name, sid, test1, test2, test3)
            print(f"Added {student.name} ({student.id}) with average {student.average:.2f} and grade {student.grade}.")
        except KeyError as exc:
            print(f"Error: {exc}")
        if input("Add another student? (y/n): ").strip().lower() != "y":
            break


def update_score(records: StudentRecords) -> None:
    sid = prompt_non_empty("Student ID to update: ")
    if sid not in records.students:
        print(f"Student ID {sid} not found.")
        return
    test_number = 0
    while test_number not in (1, 2, 3):
        try:
            test_number = int(input("Test number to update (1-3): ").strip())
        except ValueError:
            test_number = 0
        if test_number not in (1, 2, 3):
            print("Please enter 1, 2, or 3.")
    score = prompt_float("New score: ")
    try:
        records.set_score(sid, test_number, score)
        student = records.students[sid]
        print(f"Updated {student.name} ({student.id}): Test{test_number} = {score:.2f}, average now {student.average:.2f}, grade {student.grade}.")
    except Exception as exc:
        print(f"Error: {exc}")


def show_report(records: StudentRecords) -> None:
    print("\nGrade Report")
    print_table(records.list_students())


def show_stats(records: StudentRecords) -> None:
    stats = records.class_stats()
    print("\nClass statistics:")
    print(f"  Highest average: {format_score(stats['highest'])}")
    print(f"  Lowest average:  {format_score(stats['lowest'])}")
    print(f"  Class average:  {format_score(stats['class_average'])}")


def search_students(records: StudentRecords) -> None:
    query = prompt_non_empty("Enter student name to search: ")
    matches = records.search_by_name(query)
    if not matches:
        print("No students matched that name.")
        return
    print_table(matches)


def save_records(records: StudentRecords) -> None:
    try:
        records.save(DATA_FILE)
        print(f"Records saved to {DATA_FILE}.")
    except Exception as exc:
        print(f"Failed to save records: {exc}")


def load_records(records: StudentRecords) -> None:
    try:
        records.load(DATA_FILE)
        print(f"Loaded {len(records.students)} records from {DATA_FILE}.")
    except FileNotFoundError:
        print(f"No existing {DATA_FILE} found; starting with an empty grade book.")
    except Exception as exc:
        print(f"Failed to load records: {exc}")


def parse_command(command: str) -> str:
    if command == chr(27):
        return "exit"
    menu = {
        "1": "add",
        "2": "list",
        "3": "search",
        "4": "stats",
        "5": "save_exit",
    }
    normalized = command.strip().lower()
    return menu.get(normalized, normalized)


def main() -> None:
    records = StudentRecords()
    print("Student Grade Calculator")
    load_records(records)

    while True:
        print_menu()
        command = input("\nSelect an option (1-5) or press ESC to exit: ")
        action = parse_command(command)
        if action == "add":
            add_students(records)
        elif action == "list":
            print_table(records.list_students())
        elif action == "search":
            search_students(records)
        elif action == "stats":
            show_stats(records)
        elif action == "save_exit":
            save_records(records)
            print("Exiting program.")
            break
        elif action == "exit":
            print("Exiting program.")
            break
        else:
            print("Unknown command, please enter a number between 1 and 5.")


if __name__ == "__main__":
    main()
