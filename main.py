from time import sleep

from json_storage import (
    StudentFile,
    StudentFileChangedError,
    StudentStorageError,
    load_students,
    save_students,
    student_record_errors,
)
from manager import StudentManager
from student import Student
from utils import clean_text


STUDENTS_FILE = "students.json"
MENU = """
            menu ...
            1. add_student
            2. show_students
            3. search_student
            4. delete_student
            5. load_json
            6. save_json
            7. exit
"""


def confirm(prompt):
    while True:
        answer = input(f"{prompt} [y/n] ").strip().lower()
        if answer in ("y", "yes", "n", "no"):
            return answer in ("y", "yes")
        print("Please enter y or n.")


def repair_record(record, student_ids):
    fields = record.fields.copy()
    converters = {"id": int, "name": clean_text, "score": float}
    errors = student_record_errors(fields, student_ids)
    while errors:
        field, problem = next(iter(errors.items()))
        value = input(f"Record {record.position}: {field} ({problem}). Enter a new value: ")
        try:
            fields[field] = converters[field](value)
        except ValueError:
            print(f"Enter a valid {field}.")
            continue
        errors = student_record_errors(fields, student_ids)
    return Student.from_dict(fields)


def repair_students(students, invalid_records):
    student_ids = {student.id for student in students}
    for record in invalid_records:
        errors = student_record_errors(record.fields, student_ids)
        problems = ", ".join(f"{field}: {error}" for field, error in errors.items())
        print(f"Record {record.position}: {problems or 'no remaining field errors'}.")
        if confirm(f"Repair record {record.position}?"):
            repaired = repair_record(record, student_ids)
            students.append(repaired)
            student_ids.add(repaired.id)
        else:
            print(f"Record {record.position} will be left out of the new file.")


def save_changes(path, manager, student_file):
    students = manager.show_students()
    needs_recovery = bool(student_file.invalid_records)
    if needs_recovery:
        if not confirm(f"Replace '{path}' after backing up the original?"):
            print("Original file kept. Changes were not saved.")
            return None
        repair_students(students, student_file.invalid_records)

    while True:
        try:
            content, backup = save_students(
                path, students, expected_bytes=student_file.original_bytes, create_backup=needs_recovery
            )
        except StudentFileChangedError as error:
            print(f"{error} Your list is still in memory.")
            if needs_recovery:
                print("Pending repairs were not applied. Use option 5 to review the current file.")
            return None
        except StudentStorageError as error:
            print(error)
            if not needs_recovery:
                print("Save failed. Your list is still in memory. Use option 6 to try again.")
                return None
            if not confirm("Retry saving these repairs?"):
                print("Pending repairs were not applied. Use option 6 to try recovery again.")
                return None
        else:
            print(f"Saved {len(students)} student(s) to '{path}'.")
            if backup is not None:
                print(f"Original backup: '{backup}'.")
            return StudentFile(students, [], content)


def manager_from_file(path, student_file):
    reserved_ids = []
    for record in student_file.invalid_records:
        problems = ", ".join(f"{field}: {error}" for field, error in record.errors.items())
        print(f"Skipped record {record.position} in '{path}': {problems}.")
        student_id = record.fields.get("id")
        if type(student_id) is int and student_id > 0:
            reserved_ids.append(student_id)

    print(f"Loaded {len(student_file.students)} valid student(s).")
    if student_file.invalid_records:
        print("Use option 6 to review the skipped records and save.")
    return StudentManager(student_file.students, reserved_ids=reserved_ids)


def main(path=STUDENTS_FILE):
    manager = StudentManager()
    student_file = StudentFile([], [])
    has_changes = False
    print("Use option 5 to load existing students and option 6 to save changes.")

    try:
        while True:
            print(MENU)
            command = input("what do you want to do ?  ").strip()

            if command == "1":
                try:
                    name = clean_text(input("enter the name: "))
                    score = float(input("Enter score: "))
                    manager.add_student(name, score)
                except ValueError as error:
                    print(error)
                else:
                    has_changes = True
                    print("Student added in memory. Use option 6 to save.")
                sleep(0.5)

            elif command == "2":
                for student in manager.show_students():
                    print(f"ID: {student.id} ; NAME: {student.name} ; SCORE: {student.score}")
                sleep(0.5)

            elif command == "3":
                try:
                    student_id = int(input("please enter student id to find ... "))
                except ValueError as error:
                    print(error)
                else:
                    student = manager.search_student(student_id)
                    if student is None:
                        print("student not find !!! ")
                    else:
                        print(f"student is find \n ID: {student.id} ; NAME: {student.name} ; SCORE: {student.score} ")
                sleep(0.5)

            elif command == "4":
                try:
                    student_id = int(input("please enter student id to delete... "))
                except ValueError as error:
                    print(error)
                else:
                    if manager.delete_student(student_id):
                        has_changes = True
                        print("Student deleted in memory. Use option 6 to save.")
                    else:
                        print("student is not exict for delete !!! ")
                sleep(0.5)

            elif command == "5":
                try:
                    loaded = load_students(path)
                except StudentStorageError as error:
                    print(f"{error} Your list is still in memory.")
                    continue
                if loaded.original_bytes is None:
                    print(f"'{path}' does not exist. Your list is still in memory.")
                    if student_file.original_bytes is None:
                        print("Use option 6 when you want to create it.")
                    continue
                if has_changes and not confirm("Discard unsaved changes and load from JSON?"):
                    continue
                manager = manager_from_file(path, loaded)
                student_file = loaded
                has_changes = False

            elif command == "6":
                saved = save_changes(path, manager, student_file)
                if saved is not None:
                    manager = StudentManager(saved.students)
                    student_file = saved
                    has_changes = False

            elif command == "7":
                if has_changes and not confirm("Exit without saving your changes?"):
                    continue
                break

            else:
                print("invalid input \n please try again")
                sleep(2)
    except (EOFError, KeyboardInterrupt):
        if has_changes:
            print("\nInput ended. Unsaved changes were not written to JSON.")


if __name__ == "__main__":
    main()
