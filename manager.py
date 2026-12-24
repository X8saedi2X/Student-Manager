from itertools import chain

from student import Student


class StudentManager:
    def __init__(self, students=(), *, reserved_ids=()):
        self.students = list(students)
        self.reserved_ids = tuple(reserved_ids)

    def add_student(self,name,score):
        current_ids = (student.id for student in self.students)
        new_id = max(chain(current_ids, self.reserved_ids), default=0) + 1
        new_student = Student(new_id, name, score)
        self.students.append(new_student)

    def show_students(self):
        return self.students.copy()

    def search_student(self,id):
        for student in self.students:
            if student.id == id:
                return student
        return None

    def delete_student(self,id):
        student = self.search_student(id)
        if student is None:
            return False
        self.students.remove(student)
        return True
