from manager import StudentManager
from time import sleep
from utils import clean_text


manager = StudentManager()
manager.load_from_json()


while True:
    print("""
            menu ...
            1. add_student
            2. show_students
            3. search_student
            4. delete_student
            5. exit
""")
    command = input(f"what do you want to do ?  ")

    if command == "1":
        try :
            print(f" adding new student... ")
            name = clean_text(input("enter the name: "))
            score = float(input("Enter score: "))   

            manager.add_student(name, score)
            manager.save_to_json()
            sleep(0.5)
        except ValueError as error:
            print(error)


    elif command == "2":
        for student in manager.show_students():
            print(f"ID: {student.id} ; NAME: {student.name} ; SCORE: {student.score}")
        sleep(0.5)


    elif command == "3":
        try:
            search = int(input("please enter student id to find ... "))
            student = manager.search_student(search)
            if student is None:
                print("student not find !!! ")
            else:
                print(f"student is find \n ID: {student.id} ; NAME: {student.name} ; SCORE: {student.score} ")
            sleep(0.5)
        except ValueError as error:
            print(error)


    elif command == "4":
        try:
            search = int(input("please enter student id to delete... "))
            if not manager.delete_student(search):
                print("student is not exict for delete !!! ")
            manager.save_to_json()
            sleep(0.5)
        except ValueError as error:
            print(error)


    elif command == "5":
        break


    else:
        print("invalid input \n please try again")
        sleep(2)








