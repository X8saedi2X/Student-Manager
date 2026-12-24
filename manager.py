from student import Student
import json


class StudentManager:
    def __init__(self):
        self.students = []

    def add_student(self,name,score):
        if self.students:
            new_id = max(student.id for student in self.students) + 1
        else:
            new_id = 1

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

    def load_from_json(self):
        try:
            with open("students.json", "r") as file:
                data = json.load(file)

            for item in data:
                student = Student.from_dict(item)
                self.students.append(student)
        except FileNotFoundError:
            self.students = []

    def save_to_json(self):
        data =[]
        for student in self.students:
            data.append(student.to_dict())

        with open("students.json" , "w") as file:
            json.dump(data , file)








