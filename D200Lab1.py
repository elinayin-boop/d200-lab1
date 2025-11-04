# # Node class to be a part of Linked List
# class Node:
#     def __init__(self, data):
#         self.data = data
#         self.next = None
#
# # Create a class called LinkedList
# class LinkedList:
#     def __init__(self):
#         self.head = None
#
#     # Add a node at the begining
#     def add_first(self, data):
#         """ Add Firdt Node"""
#
#
#     ### Insert at the end
#     def add_last(self, data):
#         """ Add node at last position"""
#
#
#     def add_at_index(self, data,newdata):
#         """Add node at a specifiec newdata"""
#
#
#
#     def print_linked_list(self):
#         """ print the  linked list"""
#
#
#     def check_head(self):
#         return True if self.head is not None else False
#
#     def linked_size(self):
#         """ Get the size of linked list"""
#
#
#     def delete_node(self,data):
#         """ delete the linked linked list node"""
#         pass
#
#     def delete_first_node(self):
#         """ delete the linked linked list first node"""
#         pass
#
#     def delete_last_node(self):
#         """ delete the linked linked list last node"""
#         pass
#
#     def delete_at_index(self,data):
#         """ delete the linked linked list node"""
#         pass
#
#     def reverse(self):
#         """ This function reverse the list"""
#
#
# def linkedList():
#     ll=LinkedList()
#     ll.add_first(4)
#     ll.add_first(5)
#     ll.add_first(7)
#     ll.add_first(8)
#     ll.add_first(9)
#     ll.add_last(20)
#     ll.add_at_index(4,21)
#     ll.add_at_index(11,3)
#     print("\nLinked List 1st time")
#     ll.print_linked_list()
#     print("Linked List 2nd time")
#     ll.print_linked_list()
#     ll.linked_size()
#
# if __name__ == "__main__":
#     linkedList()

import csv
import time
import os
import random
from cryptography.fernet import Fernet
from typing import List, Dict, Any


# -------------------------- 密码加密工具 --------------------------
def generate_key() -> None:
    """Generate encryption key (only needed for first run)"""
    if not os.path.exists("secret.key"):
        key = Fernet.generate_key()
        with open("secret.key", "wb") as key_file:
            key_file.write(key)


def load_key() -> bytes:
    """Load encryption key from file"""
    with open("secret.key", "rb") as key_file:
        return key_file.read()


def encrypt_password(password: str) -> str:
    """Encrypt password and return as string"""
    key = load_key()
    fernet = Fernet(key)
    encrypted_pwd = fernet.encrypt(password.encode())
    return encrypted_pwd.decode()


def decrypt_password(encrypted_pwd: str) -> str:
    """Decrypt encrypted password string"""
    key = load_key()
    fernet = Fernet(key)
    decrypted_pwd = fernet.decrypt(encrypted_pwd.encode())
    return decrypted_pwd.decode()


# -------------------------- CSV读写工具 --------------------------
def read_csv(file_path: str, header: List[str]) -> List[Dict[str, str]]:
    """Read CSV file and return data as list of dictionaries"""
    data = []
    if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
        return data
    with open(file_path, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != header:
            raise ValueError(f"CSV header mismatch! Expected: {header}, Got: {reader.fieldnames}")
        for row in reader:
            data.append(row)
    return data


def write_csv(file_path: str, header: List[str], data: List[Dict[str, str]]) -> None:
    """Write list of dictionaries to CSV file with header"""
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        writer.writerows(data)


# -------------------------- 学生类 --------------------------
class Student:
    CSV_HEADER = ["student_id", "first_name", "last_name", "email", "course_id", "grade", "marks"]
    all_students = []  # 类级列表，存储所有学生对象（与CSV同步）

    def __init__(self, student_id: str, first_name: str, last_name: str, email: str, course_id: str, grade: str,
                 marks: int):
        self.student_id = student_id  # Unique identifier
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.course_id = course_id
        self.grade = grade
        self.marks = marks  # Numeric score

    @staticmethod
    def has_student(student_id: str) -> bool:
        """检查指定student_id是否存在（基于同步后的all_students）"""
        for student in Student.all_students:
            if student.student_id == student_id:
                return True
        return False

    @classmethod
    def _get_all_students(cls) -> List["Student"]:
        """从CSV读取所有学生，并同步到all_students"""
        csv_data = read_csv("students.csv", cls.CSV_HEADER)
        students = []
        for row in csv_data:
            students.append(Student(
                student_id=row["student_id"],
                first_name=row["first_name"],
                last_name=row["last_name"],
                email=row["email"],
                course_id=row["course_id"],
                grade=row["grade"],
                marks=int(row["marks"])
            ))
        cls.all_students = students  # 同步CSV数据到类级列表
        return students

    @classmethod
    def add_new_student(cls, first_name: str, last_name: str, email: str, course_id: str, grade: str,
                        marks: int) -> bool:
        """Add new student with unique ID"""
        students = cls._get_all_students()  # 先加载最新数据

        # Generate unique student ID
        email_prefix = email.split("@")[0]
        while True:
            student_id = f"{email_prefix}_{str(int(time.time()) % 10000)}"
            if not any(s.student_id == student_id for s in students):
                break

        new_student = Student(student_id, first_name, last_name, email, course_id, grade, marks)
        students.append(new_student)

        # Sync to CSV
        csv_data = [{"student_id": s.student_id, "first_name": s.first_name, "last_name": s.last_name,
                     "email": s.email, "course_id": s.course_id, "grade": s.grade, "marks": s.marks}
                    for s in students]
        write_csv("students.csv", cls.CSV_HEADER, csv_data)
        cls._get_all_students()  # 重新加载，确保all_students同步
        return True

    @classmethod
    def delete_student(cls, student_id: str) -> bool:
        """Delete student by ID"""
        students = cls._get_all_students()  # 加载最新数据
        original_count = len(students)
        students = [s for s in students if s.student_id != student_id]

        if len(students) == original_count:
            return False

        csv_data = [{"student_id": s.student_id, "first_name": s.first_name, "last_name": s.last_name,
                     "email": s.email, "course_id": s.course_id, "grade": s.grade, "marks": s.marks}
                    for s in students]
        write_csv("students.csv", cls.CSV_HEADER, csv_data)
        cls._get_all_students()  # 同步all_students
        return True

    @classmethod
    def modify_student_record(cls, student_id: str, **kwargs) -> bool:
        """Modify student record (supports first_name/last_name/email/course_id/grade/marks)"""
        students = cls._get_all_students()  # 加载最新数据
        target_student = next((s for s in students if s.student_id == student_id), None)

        if not target_student:
            return False

        for key, value in kwargs.items():
            if hasattr(target_student, key):
                setattr(target_student, key, int(value) if key == "marks" else value)

        csv_data = [{"student_id": s.student_id, "first_name": s.first_name, "last_name": s.last_name,
                     "email": s.email, "course_id": s.course_id, "grade": s.grade, "marks": s.marks}
                    for s in students]
        write_csv("students.csv", cls.CSV_HEADER, csv_data)
        cls._get_all_students()  # 同步all_students
        return True

    @classmethod
    def search_student(cls, search_key: str, search_field: str = "student_id") -> tuple[List["Student"], float]:
        """Search students by field, return results and time cost"""
        start_time = time.time()
        students = cls._get_all_students()  # 基于最新数据搜索
        results = []

        for s in students:
            field_value = str(getattr(s, search_field)).lower()
            if search_key.lower() in field_value:
                results.append(s)

        search_time = round(time.time() - start_time, 6)
        return results, search_time

    @classmethod
    def sort_students(cls, sort_field: str = "last_name", ascending: bool = True) -> tuple[List["Student"], float]:
        """Sort students by field, return results and time cost"""
        start_time = time.time()
        students = cls._get_all_students()  # 基于最新数据排序

        if sort_field == "last_name":
            sorted_students = sorted(students, key=lambda s: s.last_name, reverse=not ascending)
        elif sort_field == "marks":
            sorted_students = sorted(students, key=lambda s: s.marks, reverse=not ascending)
        else:
            sorted_students = students

        sort_time = round(time.time() - start_time, 6)
        return sorted_students, sort_time

    @classmethod
    def get_student_report(cls, student_id: str) -> dict:
        """Generate student grade report"""
        students = cls._get_all_students()
        target_student = next((s for s in students if s.student_id == student_id), None)
        if not target_student:
            return {"error": "Student not found"}

        return {
            "student_id": target_student.student_id,
            "name": f"{target_student.first_name} {target_student.last_name}",
            "email": target_student.email,
            "enrolled_course": target_student.course_id,
            "grade": target_student.grade,
            "marks": target_student.marks
        }


# -------------------------- 课程类 --------------------------
class Course:
    CSV_HEADER = ["course_id", "course_name", "credits", "description"]

    def __init__(self, course_id: str, course_name: str, credits: int, description: str):
        self.course_id = course_id  # Unique identifier
        self.course_name = course_name
        self.credits = credits
        self.description = description

    @classmethod
    def _get_all_courses(cls) -> List["Course"]:
        """Get all courses from CSV as Course objects"""
        csv_data = read_csv("courses.csv", cls.CSV_HEADER)
        courses = []
        for row in csv_data:
            courses.append(Course(
                course_id=row["course_id"],
                course_name=row["course_name"],
                credits=int(row["credits"]),
                description=row["description"]
            ))
        return courses

    @classmethod
    def add_new_course(cls, course_id: str, course_name: str, credits: int, description: str) -> bool:
        """Add new course with unique ID"""
        courses = cls._get_all_courses()

        if any(c.course_id == course_id for c in courses):
            return False

        new_course = Course(course_id, course_name, credits, description)
        courses.append(new_course)

        csv_data = [{"course_id": c.course_id, "course_name": c.course_name,
                     "credits": c.credits, "description": c.description}
                    for c in courses]
        write_csv("courses.csv", cls.CSV_HEADER, csv_data)
        return True

    @classmethod
    def delete_new_course(cls, course_id: str) -> bool:
        """Delete course by ID"""
        courses = cls._get_all_courses()
        original_count = len(courses)
        courses = [c for c in courses if c.course_id != course_id]

        if len(courses) == original_count:
            return False

        csv_data = [{"course_id": c.course_id, "course_name": c.course_name,
                     "credits": c.credits, "description": c.description}
                    for c in courses]
        write_csv("courses.csv", cls.CSV_HEADER, csv_data)
        return True

    @classmethod
    def modify_course(cls, course_id: str, **kwargs) -> bool:
        """修改课程信息"""
        all_courses = cls._get_all_courses()
        target_course = next((c for c in all_courses if c.course_id == course_id), None)
        if not target_course:
            return False

        valid_fields = ["course_name", "credits", "description"]
        for key, value in kwargs.items():
            if key not in valid_fields:
                continue
            if key == "credits":
                value = int(value)
            setattr(target_course, key, value)

        csv_data = [
            {"course_id": c.course_id, "course_name": c.course_name,
             "credits": c.credits, "description": c.description}
            for c in all_courses
        ]
        write_csv("courses.csv", cls.CSV_HEADER, csv_data)
        return True

    @classmethod
    def get_course_report(cls, course_id: str) -> dict:
        """Generate course grade report"""
        courses = cls._get_all_courses()
        course = next((c for c in courses if c.course_id == course_id), None)
        if not course:
            return {"error": "Course not found"}

        students = Student._get_all_students()
        course_students = [s for s in students if s.course_id == course_id]

        return {
            "course_id": course.course_id,
            "course_name": course.course_name,
            "credits": course.credits,
            "enrolled_students_count": len(course_students),
            "students": [{"name": f"{s.first_name} {s.last_name}", "student_id": s.student_id, "marks": s.marks}
                         for s in course_students]
        }


# -------------------------- 教授类 --------------------------
class Professor:
    CSV_HEADER = ["professor_id", "name", "email", "rank", "course_id"]

    def __init__(self, professor_id: str, name: str, email: str, rank: str, course_id: str):
        self.professor_id = professor_id  # Unique identifier
        self.name = name
        self.email = email
        self.rank = rank
        self.course_id = course_id  # Taught course ID

    @classmethod
    def _get_all_professors(cls) -> List["Professor"]:
        """Get all professors from CSV as Professor objects"""
        csv_data = read_csv("professors.csv", cls.CSV_HEADER)
        professors = []
        for row in csv_data:
            professors.append(Professor(
                professor_id=row["professor_id"],
                name=row["name"],
                email=row["email"],
                rank=row["rank"],
                course_id=row["course_id"]
            ))
        return professors

    @classmethod
    def add_new_professor(cls, name: str, email: str, rank: str, course_id: str) -> bool:
        """Add new professor with unique ID"""
        professors = cls._get_all_professors()

        name_initials = "".join([word[0].upper() for word in name.split()])
        while True:
            professor_id = f"{name_initials}_{str(int(time.time()) % 10000)}"
            if not any(p.professor_id == professor_id for p in professors):
                break

        new_professor = Professor(professor_id, name, email, rank, course_id)
        professors.append(new_professor)

        csv_data = [{"professor_id": p.professor_id, "name": p.name, "email": p.email,
                     "rank": p.rank, "course_id": p.course_id}
                    for p in professors]
        write_csv("professors.csv", cls.CSV_HEADER, csv_data)
        return True

    @classmethod
    def delete_professor(cls, professor_id: str) -> bool:
        """Delete professor by ID"""
        professors = cls._get_all_professors()
        original_count = len(professors)
        professors = [p for p in professors if p.professor_id != professor_id]

        if len(professors) == original_count:
            return False

        csv_data = [{"professor_id": p.professor_id, "name": p.name, "email": p.email,
                     "rank": p.rank, "course_id": p.course_id}
                    for p in professors]
        write_csv("professors.csv", cls.CSV_HEADER, csv_data)
        return True

    @classmethod
    def modify_professor(cls, professor_id: str, **kwargs) -> bool:
        """修改教授信息"""
        all_professors = cls._get_all_professors()
        target_prof = next((p for p in all_professors if p.professor_id == professor_id), None)
        if not target_prof:
            return False

        valid_fields = ["name", "email", "rank", "course_id"]
        for key, value in kwargs.items():
            if key in valid_fields:
                setattr(target_prof, key, value)

        csv_data = [
            {"professor_id": p.professor_id, "name": p.name, "email": p.email,
             "rank": p.rank, "course_id": p.course_id}
            for p in all_professors
        ]
        write_csv("professors.csv", cls.CSV_HEADER, csv_data)
        return True

    @classmethod
    def get_professor_report(cls, professor_id: str) -> dict:
        """Generate professor teaching report"""
        professors = cls._get_all_professors()
        professor = next((p for p in professors if p.professor_id == professor_id), None)
        if not professor:
            return {"error": "Professor not found"}

        course_report = Course.get_course_report(professor.course_id)
        if "error" in course_report:
            return {"error": f"Taught course {professor.course_id} not found"}

        return {
            "professor_id": professor.professor_id,
            "name": professor.name,
            "email": professor.email,
            "rank": professor.rank,
            "taught_course": course_report["course_name"],
            "total_students": course_report["enrolled_students_count"],
            "student_performances": course_report["students"]
        }


# -------------------------- 成绩统计类 --------------------------
class Grades:
    @classmethod
    def calculate_course_stats(cls, course_id: str) -> dict:
        """Calculate course statistics (average, median, max, min)"""
        students = Student._get_all_students()
        course_marks = [s.marks for s in students if s.course_id == course_id]

        if not course_marks:
            return {"error": "No grade data for this course"}

        total = sum(course_marks)
        count = len(course_marks)
        average = round(total / count, 2)

        sorted_marks = sorted(course_marks)
        if count % 2 == 1:
            median = sorted_marks[count // 2]
        else:
            median = round((sorted_marks[count // 2 - 1] + sorted_marks[count // 2]) / 2, 2)

        return {
            "course_id": course_id,
            "total_students": count,
            "average_marks": average,
            "median_marks": median,
            "max_marks": max(course_marks),
            "min_marks": min(course_marks)
        }


# -------------------------- 登录类 --------------------------
class LoginUser:
    CSV_HEADER = ["user_id", "password_encrypted", "role"]  # role: student/professor/admin

    def __init__(self, user_id: str, password_encrypted: str, role: str):
        self.user_id = user_id  # Unique (email)
        self.password_encrypted = password_encrypted
        self.role = role

    @classmethod
    def _get_all_users(cls) -> List["LoginUser"]:
        """Get all users from CSV as LoginUser objects"""
        csv_data = read_csv("login.csv", cls.CSV_HEADER)
        users = []
        for row in csv_data:
            users.append(LoginUser(
                user_id=row["user_id"],
                password_encrypted=row["password_encrypted"],
                role=row["role"]
            ))
        return users

    @classmethod
    def register_user(cls, user_id: str, password: str, role: str) -> bool:
        """Register new user with encrypted password"""
        users = cls._get_all_users()

        if any(u.user_id == user_id for u in users):
            return False

        encrypted_pwd = encrypt_password(password)
        new_user = LoginUser(user_id, encrypted_pwd, role)
        users.append(new_user)

        csv_data = [{"user_id": u.user_id, "password_encrypted": u.password_encrypted, "role": u.role}
                    for u in users]
        write_csv("login.csv", cls.CSV_HEADER, csv_data)
        return True

    @classmethod
    def login(cls, user_id: str, password: str) -> tuple[bool, str]:
        """Authenticate user, return (success, role/error)"""
        users = cls._get_all_users()
        user = next((u for u in users if u.user_id == user_id), None)

        if not user:
            return False, "User not found"

        try:
            decrypted_pwd = decrypt_password(user.password_encrypted)
            return (True, user.role) if decrypted_pwd == password else (False, "Incorrect password")
        except:
            return False, "Password decryption failed"

    @classmethod
    def change_password(cls, user_id: str, old_password: str, new_password: str) -> bool:
        """Change password after verifying old one"""
        success, _ = cls.login(user_id, old_password)
        if not success:
            return False

        users = cls._get_all_users()
        for u in users:
            if u.user_id == user_id:
                u.password_encrypted = encrypt_password(new_password)
                break

        csv_data = [{"user_id": u.user_id, "password_encrypted": u.password_encrypted, "role": u.role}
                    for u in users]
        write_csv("login.csv", cls.CSV_HEADER, csv_data)
        return True


# -------------------------- 主程序 --------------------------
def main():
    generate_key()  # Initialize encryption key

    print("=" * 50)
    print("        CheckMyGrade Application - DATA 200 Project")
    print("=" * 50)

    while True:
        print("\n[Main Menu]")
        print("1. Login/Register")
        print("2. Student Management (Add/Delete/Modify/Search/Sort)")
        print("3. Course Management (Add/Delete/Modify/Report)")
        print("4. Professor Management (Add/Delete/Modify/Report)")
        print("5. Grade Statistics (Average/Median)")
        print("6. Exit")

        choice = input("Enter operation number (1-6): ").strip()

        # 1. Login/Register
        if choice == "1":
            print("\n[Login/Register]")
            sub_choice = input("1. Login  2. Register: ").strip()
            if sub_choice == "1":
                user_id = input("Enter email (user ID): ").strip()
                password = input("Enter password: ").strip()
                success, msg = LoginUser.login(user_id, password)
                print("Login successful! Role:", msg) if success else print("Login failed:", msg)
            elif sub_choice == "2":
                user_id = input("Enter email (as user ID): ").strip()
                password = input("Enter password (e.g., Welcome12#_): ").strip()
                role = input("Enter role (student/professor): ").strip().lower()
                if role not in ["student", "professor"]:
                    print("Role must be 'student' or 'professor'!")
                    continue
                success = LoginUser.register_user(user_id, password, role)
                print("Registration successful!") if success else print("Registration failed: User already exists")
            else:
                print("Invalid sub-choice! Please enter 1 or 2.")

        # 2. Student Management
        elif choice == "2":
            print("\n[Student Management]")
            sub_choice = input(
                "1. Add Student  2. Delete Student  3. Modify Student  4. Search Student  5. Sort Students: ").strip()

            if sub_choice == "1":
                first_name = input("Enter first name: ").strip()
                last_name = input("Enter last name: ").strip()
                email = input("Enter email: ").strip()
                course_id = input("Enter course ID (e.g., DATA200): ").strip()
                grade = input("Enter grade (e.g., A/B/C): ").strip()
                marks = input("Enter marks (0-100): ").strip()
                if not marks.isdigit() or not (0 <= int(marks) <= 100):
                    print("Marks must be an integer between 0 and 100!")
                    continue
                success = Student.add_new_student(first_name, last_name, email, course_id, grade, int(marks))
                print("Student added successfully!") if success else print("Failed to add student")

            elif sub_choice == "2":
                student_id = input("Enter student ID to delete: ").strip()
                if not student_id:
                    print("Student ID cannot be empty!")
                    continue
                success = Student.delete_student(student_id)
                if success:
                    print(f"Student with ID {student_id} deleted successfully!")
                else:
                    print(f"Failed to delete: Student ID {student_id} not found")

            elif sub_choice == "3":
                student_id = input("Enter student ID to modify: ").strip()
                if not student_id:
                    print("Student ID cannot be empty!")
                    continue

                if not Student.has_student(student_id):
                    print(f"Student ID {student_id} not found!")
                    continue

                modify_field = input(
                    "Enter field to modify (first_name/last_name/email/course_id/grade/marks): ").strip()
                valid_fields = ["first_name", "last_name", "email", "course_id", "grade", "marks"]
                if modify_field not in valid_fields:
                    print(f"Invalid field! Must be one of: {', '.join(valid_fields)}")
                    continue

                new_value = input(f"Enter new {modify_field}: ").strip()
                if modify_field == "marks":
                    if not new_value.isdigit() or not (0 <= int(new_value) <= 100):
                        print("Marks must be an integer between 0 and 100!")
                        continue
                    new_value = int(new_value)

                success = Student.modify_student_record(student_id, **{modify_field: new_value})
                if success:
                    print(f"Student {student_id} {modify_field} updated to {new_value} successfully!")
                else:
                    print(f"Failed to update {modify_field} for student {student_id}")

            elif sub_choice == "4":
                search_field = input("Enter search field (student_id/email/first_name): ").strip()
                if search_field not in ["student_id", "email", "first_name"]:
                    print("Search field must be 'student_id', 'email', or 'first_name'!")
                    continue
                search_key = input(f"Enter {search_field} keyword: ").strip()
                results, search_time = Student.search_student(search_key, search_field)
                print(f"\nSearch completed! Time cost: {search_time:.4f}s, Found {len(results)} results:")
                for s in results:
                    print(f"ID: {s.student_id}, Name: {s.first_name} {s.last_name}, Email: {s.email}, Marks: {s.marks}")

            elif sub_choice == "5":
                sort_by = input("Enter sort field (last_name/marks): ").strip()
                if sort_by not in ["last_name", "marks"]:
                    print("Sort field must be 'last_name' or 'marks'!")
                    continue

                sort_order = input("Enter sort order (asc/desc): ").strip().lower()
                if sort_order not in ["asc", "desc"]:
                    print("Sort order must be 'asc' (ascending) or 'desc' (descending)!")
                    continue
                ascending = (sort_order == "asc")

                sorted_students, sort_time = Student.sort_students(sort_by, ascending)
                print(f"\nSort completed! Time cost: {sort_time:.4f}s, {len(sorted_students)} students sorted:")
                for s in sorted_students[:10]:  # 显示前10条
                    if sort_by == "last_name":
                        print(f"Name: {s.first_name} {s.last_name} (ID: {s.student_id}), Marks: {s.marks}")
                    else:
                        print(f"Marks: {s.marks} (ID: {s.student_id}), Name: {s.first_name} {s.last_name}")

            else:
                print("Invalid sub-choice! Please enter 1-5.")

        # 3. Course Management
        elif choice == "3":
            print("\n[Course Management]")
            sub_choice = input("1. Add Course  2. Delete Course  3. Modify Course  4. View Course Report: ").strip()
            if sub_choice == "1":
                course_id = input("Enter unique course ID (e.g., DATA200): ").strip()
                course_name = input("Enter course name: ").strip()
                credits = input("Enter credits (e.g., 3): ").strip()
                if not credits.isdigit() or int(credits) <= 0:
                    print("Credits must be a positive integer!")
                    continue
                description = input("Enter course description: ").strip()
                success = Course.add_new_course(course_id, course_name, int(credits), description)
                print("Course added successfully!") if success else print("Failed to add course: ID exists")

            elif sub_choice == "2":
                course_id = input("Enter course ID to delete: ").strip()
                success = Course.delete_new_course(course_id)
                print(f"Course {course_id} deleted successfully!") if success else print(f"Course {course_id} not found")

            elif sub_choice == "3":
                course_id = input("Enter course ID to modify: ").strip()
                modify_field = input("Enter field to modify (course_name/credits/description): ").strip()
                valid_fields = ["course_name", "credits", "description"]
                if modify_field not in valid_fields:
                    print(f"Invalid field! Must be one of: {', '.join(valid_fields)}")
                    continue
                new_value = input(f"Enter new {modify_field}: ").strip()
                if modify_field == "credits":
                    if not new_value.isdigit() or int(new_value) <= 0:
                        print("Credits must be a positive integer!")
                        continue
                    new_value = int(new_value)
                success = Course.modify_course(course_id, **{modify_field: new_value})
                print(f"Course {course_id} updated successfully!") if success else print(f"Course {course_id} not found")

            elif sub_choice == "4":
                course_id = input("Enter course ID for report: ").strip()
                report = Course.get_course_report(course_id)
                if "error" in report:
                    print(report["error"])
                else:
                    print(f"\n[Course Report: {report['course_id']}]")
                    print(f"Name: {report['course_name']}")
                    print(f"Credits: {report['credits']}")
                    print(f"Enrolled students: {report['enrolled_students_count']}")
                    print("Top 5 students:")
                    for s in sorted(report["students"], key=lambda x: x["marks"], reverse=True)[:5]:
                        print(f"  {s['name']} (ID: {s['student_id']}): {s['marks']} marks")

            else:
                print("Invalid sub-choice! Please enter 1-4.")

        # 4. Professor Management
        elif choice == "4":
            print("\n[Professor Management]")
            sub_choice = input("1. Add Professor  2. Delete Professor  3. Modify Professor  4. View Report: ").strip()
            if sub_choice == "1":
                name = input("Enter professor name: ").strip()
                email = input("Enter email: ").strip()
                rank = input("Enter rank (e.g., Assistant/Associate/Professor): ").strip()
                course_id = input("Enter taught course ID: ").strip()
                success = Professor.add_new_professor(name, email, rank, course_id)
                print("Professor added successfully!") if success else print("Failed to add professor")

            elif sub_choice == "2":
                prof_id = input("Enter professor ID to delete: ").strip()
                success = Professor.delete_professor(prof_id)
                print(f"Professor {prof_id} deleted successfully!") if success else print(f"Professor {prof_id} not found")

            elif sub_choice == "3":
                prof_id = input("Enter professor ID to modify: ").strip()
                modify_field = input("Enter field to modify (name/email/rank/course_id): ").strip()
                valid_fields = ["name", "email", "rank", "course_id"]
                if modify_field not in valid_fields:
                    print(f"Invalid field! Must be one of: {', '.join(valid_fields)}")
                    continue
                new_value = input(f"Enter new {modify_field}: ").strip()
                success = Professor.modify_professor(prof_id, **{modify_field: new_value})
                print(f"Professor {prof_id} updated successfully!") if success else print(f"Professor {prof_id} not found")

            elif sub_choice == "4":
                prof_id = input("Enter professor ID for report: ").strip()
                report = Professor.get_professor_report(prof_id)
                if "error" in report:
                    print("error")
                else:
                    print(f"\n[Professor Report: {report['professor_id']}]")
                    print(f"Name: {report['name']}")
                    print(f"Email: {report['email']}")
                    print(f"Rank: {report['rank']}")
                    print(f"Taught Course: {report['taught_course']}")
                    print(f"Total Enrolled Students: {report['total_students']}")
                    print("Top 5 Students:")
                    top_students = sorted(report["student_performances"], key=lambda x: x["marks"], reverse=True)[:5]
                    for i, s in enumerate(top_students, 1):
                        print(f" {i}. {s['name']} (ID: {s['student_id']}): {s['marks']} marks")
            else:
                print("Invalid sub-choice! Please enter 1-4.")
        elif choice == "5":
                print("\n[Grade Statistics]")
                course_id = input("Enter course ID to calculate statistics: ").strip()
                stats = Grades.calculate_course_stats(course_id)
                if "error" in stats:
                    print(stats["error"])
                else:
                    print(f"\n[Course Statistics: {stats['course_id']}]")
                    print(f"Total Students: {stats['total_students']}")
                    print(f"Average Marks: {stats['average_marks']}")
                    print(f"Median Marks: {stats['median_marks']}")
                    print(f"Highest Marks: {stats['max_marks']}")
                    print(f"Lowest Marks: {stats['min_marks']}")
        elif choice == "6":
                print("Exiting application. Goodbye!")
                break
        else:
                print("Invalid choice! Please enter a number between 1 and 6.")
if __name__ == "__main__":
     main()
import unittest
import os



class TestCheckMyGradeSystemWith1000Students(unittest.TestCase):
    """针对1000个学生的单元测试：覆盖核心功能在大规模数据下的正确性"""

    def setUp(self):
        """初始化1000个学生、课程、用户数据（确保测试环境独立）"""
        self.clear_test_data()  # 清空旧数据

        # 1. 注册测试用户
        LoginUser.register_user("test_stu@school.com", "Stu123#", "student")
        LoginUser.register_user("test_prof@school.com", "Prof456#", "professor")

        # 2. 添加2门测试课程（用于分配1000个学生）
        Course.add_new_course("DATA101", "Intro to Data", 3, "Basic concepts")
        Course.add_new_course("DATA200", "Advanced Data", 4, "Statistical analysis")
        Course.add_new_course("DATA200", "Advanced Data", 4, "Statistical analysis")

        # 3. 批量添加1000个学生（关键：按规则分配课程和成绩，便于后续统计验证）
        for i in range(1000):  # 核心调整：创建1000个学生
            # 课程分配：偶数i→DATA200，奇数i→DATA101（各500人）
            course_id = "DATA200" if i % 2 == 0 else "DATA101"
            # 成绩设置：50 + i（确保成绩范围可预测，便于统计测试）
            marks = 50 + i  # 成绩从50（i=0）到1049（i=999）

            Student.add_new_student(
                first_name=f"Stu{i}",
                last_name="Test",
                email=f"stu{i}@school.com",
                course_id=course_id,
                grade="A" if marks >= 900 else ("B" if marks >= 700 else "C"),  # 按成绩分等级
                marks=marks
            )

        # 4. 添加负责DATA200的教授
        Professor.add_new_professor(
            name="Dr. Large",
            email="large@school.com",
            rank="Professor",
            course_id="DATA200"
        )

    # def tearDown(self):
    #     """测试后清理数据，避免影响其他测试"""
    #     self.clear_test_data()

    def clear_test_data(self):
        """清空所有CSV文件（仅保留表头）"""
        write_csv("students.csv", Student.CSV_HEADER, [])
        write_csv("courses.csv", Course.CSV_HEADER, [])
        write_csv("professors.csv", Professor.CSV_HEADER, [])
        write_csv("login.csv", LoginUser.CSV_HEADER, [])

    # -------------------------- 学生管理测试（1000人场景） --------------------------
    def test_student_creation_large_scale(self):
        """测试大规模学生添加：验证1000个学生创建成功，新增后总数正确"""
        # 初始1000个学生，新增1个
        Student.add_new_student(
            first_name="Extra",
            last_name="Student",
            email="extra@school.com",
            course_id="DATA200",
            grade="A",
            marks=1050
        )
        # 预期总数：1000 + 1 = 1001
        self.assertEqual(
            len(Student._get_all_students()),
            1001,
            "Large-scale student creation failed: count mismatch"
        )

    def test_student_deletion_large_scale(self):
        """测试大规模学生删除：验证删除1个后总数正确，且目标学生已移除"""
        # 获取第1个学生的ID
        all_students = Student._get_all_students()
        target_id = all_students[0].student_id  # 取第1个学生的ID

        # 执行删除
        delete_success = Student.delete_student(target_id)
        self.assertTrue(delete_success, "Large-scale deletion failed: return False")

        # 预期总数：1000 - 1 = 999
        self.assertEqual(
            len(Student._get_all_students()),
            999,
            "Large-scale deletion failed: count not reduced"
        )

        # 验证目标学生已不存在
        remaining_ids = [s.student_id for s in Student._get_all_students()]
        self.assertNotIn(target_id, remaining_ids, "Large-scale deletion failed: target still exists")

    def test_student_search_large_scale(self):
        """测试大规模数据下的搜索：验证按邮箱模糊匹配能找到正确结果"""
        # 搜索邮箱包含"stu500"的学生（预期1个：stu500@school.com）
        results, search_time = Student.search_student("stu500", "email")
        self.assertEqual(len(results), 1, "Large-scale search failed: no result for 'stu500'")
        self.assertEqual(results[0].email, "stu500@school.com", "Large-scale search failed: wrong match")

        # 验证搜索效率（1000条数据搜索应在0.1秒内完成）
        self.assertLess(search_time, 0.1, "Large-scale search too slow: time exceeds limit")

    # -------------------------- 课程管理测试（500人/课程） --------------------------
    def test_course_report_large_scale(self):
        """测试课程报告：验证DATA200课程的学生数量为500（1000人中的一半）"""
        report = Course.get_course_report("DATA200")
        self.assertNotIn("error", report, "Large-scale course report failed: course not found")

        # 预期500人（因为setUp中偶数i的学生选DATA200，共1000/2=500）
        self.assertEqual(
            report["enrolled_students_count"],
            500,
            "Large-scale course report failed: student count mismatch"
        )

    # -------------------------- 成绩统计测试（500人课程的统计） --------------------------
    def test_grade_statistics_large_scale(self):
        """测试大规模成绩统计：验证DATA200课程的平均分、中位数正确"""
        stats = Grades.calculate_course_stats("DATA200")
        self.assertNotIn("error", stats, "Large-scale grade stats failed: no data")

        # DATA200的学生是i=0,2,4,...,998（共500人），成绩=50+i → 50,52,54,...,1048
        # 计算预期值：
        # 平均分 =（首项 + 末项）/ 2 =（50 + 1048）/ 2 = 1098/2 = 549.0
        # 中位数 = 第250和251项的平均 → 第250项=50+2*249=548；第251项=50+2*250=550 → （548+550）/2=549.0
        self.assertEqual(stats["average_marks"], 549.0, "Large-scale stats failed: average mismatch")
        self.assertEqual(stats["median_marks"], 549.0, "Large-scale stats failed: median mismatch")
        self.assertEqual(stats["max_marks"], 1048, "Large-scale stats failed: max mismatch")
        self.assertEqual(stats["min_marks"], 50, "Large-scale stats failed: min mismatch")


class TestCourseAndProfessorManagement(unittest.TestCase):
    """补充测试：覆盖课程修改和教授的添加/删除/修改"""

    def setUp(self):
        """初始化测试环境：清空旧数据，创建基础测试数据"""
        # 清空课程和教授的CSV文件
        write_csv("courses.csv", Course.CSV_HEADER, [])
        write_csv("professors.csv", Professor.CSV_HEADER, [])

        # 预先添加1门课程和1位教授，用于修改/删除测试
        Course.add_new_course("CS101", "Intro to CS", 3, "Basic programming")
        Professor.add_new_professor("Dr. Old", "old@school.com", "Assistant", "CS101")

    def tearDown(self):
        """测试后清理数据"""
        write_csv("courses.csv", Course.CSV_HEADER, [])
        write_csv("professors.csv", Professor.CSV_HEADER, [])

    # -------------------------- 课程修改测试 --------------------------
    def test_course_modification(self):
        """测试课程修改功能：修改名称、学分、描述后验证正确性"""
        # 原课程信息：ID=CS101，名称=Intro to CS，学分=3
        # 执行修改（假设你的Course类有modify_course方法，若没有需先实现）
        # 注意：若原代码无modify_course，需先添加（参考Student的modify逻辑）
        modify_success = Course.modify_course(
            course_id="CS101",
            course_name="Introduction to Computer Science",  # 新名称
            credits=4,  # 新学分
            description="Updated: Basic programming + algorithms"  # 新描述
        )
        self.assertTrue(modify_success, "Course modification failed: return False")

        # 验证修改结果
        updated_course = next(c for c in Course._get_all_courses() if c.course_id == "CS101")
        self.assertEqual(updated_course.course_name, "Introduction to Computer Science", "Course name not updated")
        self.assertEqual(updated_course.credits, 4, "Course credits not updated")
        self.assertIn("algorithms", updated_course.description, "Course description not updated")

    # -------------------------- 教授添加/删除/修改测试 --------------------------
    def test_professor_creation(self):
        """测试教授添加：验证添加后教授存在且信息正确"""
        # 添加新教授
        add_success = Professor.add_new_professor(
            name="Dr. New",
            email="new@school.com",
            rank="Associate",
            course_id="CS101"
        )
        self.assertTrue(add_success, "Professor creation failed: return False")

        # 验证总数（初始1位 + 新增1位 = 2位）
        self.assertEqual(len(Professor._get_all_professors()), 2, "Professor count mismatch after addition")

        # 验证新增教授信息
        new_professor = next(p for p in Professor._get_all_professors() if p.email == "new@school.com")
        self.assertEqual(new_professor.name, "Dr. New", "New professor name incorrect")
        self.assertEqual(new_professor.rank, "Associate", "New professor rank incorrect")

    def test_professor_deletion(self):
        """测试教授删除：验证删除后教授不存在"""
        # 获取初始教授的ID
        initial_professors = Professor._get_all_professors()
        target_id = initial_professors[0].professor_id

        # 执行删除
        delete_success = Professor.delete_professor(target_id)
        self.assertTrue(delete_success, "Professor deletion failed: return False")

        # 验证总数（1位 → 0位）
        self.assertEqual(len(Professor._get_all_professors()), 0, "Professor count not reduced after deletion")

        # 验证目标教授已移除
        remaining_ids = [p.professor_id for p in Professor._get_all_professors()]
        self.assertNotIn(target_id, remaining_ids, "Deleted professor still exists")

    def test_professor_modification(self):
        """测试教授修改：修改姓名、邮箱、课程后验证正确性"""
        # 获取初始教授的ID
        initial_professors = Professor._get_all_professors()
        target_id = initial_professors[0].professor_id

        # 执行修改（假设你的Professor类有modify_professor方法，若没有需先实现）
        modify_success = Professor.modify_professor(
            professor_id=target_id,
            name="Dr. Updated",  # 新姓名
            email="updated@school.com",  # 新邮箱
            course_id="CS202"  # 新授课课程
        )
        self.assertTrue(modify_success, "Professor modification failed: return False")

        # 验证修改结果
        updated_prof = next(p for p in Professor._get_all_professors() if p.professor_id == target_id)
        self.assertEqual(updated_prof.name, "Dr. Updated", "Professor name not updated")
        self.assertEqual(updated_prof.email, "updated@school.com", "Professor email not updated")
        self.assertEqual(updated_prof.course_id, "CS202", "Professor course not updated")


if __name__ == "__main__":
    unittest.main()