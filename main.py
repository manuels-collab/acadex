from dotenv import load_dotenv
import os
from typing import List
from sqlalchemy import create_engine, URL, String, LargeBinary, Integer, MetaData, TIMESTAMP, ForeignKey, Enum
from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped, annotations, validates, relationship
load_dotenv()

connection_string = URL.create(
"mysql+mysqldb",
    port = os.getenv("DB_PORT"),
    password = os.getenv("DB_PASSWORD"),
    host = os.getenv("DB_HOST"),
    username = os.getenv("DB_USERNAME"),
    database = os.getenv("DB_NAME")
)

engine = create_engine(connection_string, echo=True)
metadata_obj = MetaData()

class Base(DeclarativeBase):
    metadata = metadata_obj
    annotations = {}

PROFILE_IMAGE_SIZE = 2*1024*1024

class Administrator(Base):
    __tablename__ = "administrator"
    admin_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    first_name = mapped_column(String(10))
    middle_name = mapped_column(String(10))
    last_name = mapped_column(String(10))
    date_joined = mapped_column(TIMESTAMP)
    profile_image = mapped_column(LargeBinary(length=PROFILE_IMAGE_SIZE))
    email = mapped_column(String(20))
    teachers : Mapped[List['Teacher']] = relationship(back_populates="admin")
    courses: Mapped[List['Course']] = relationship(back_populates="admin_courses")
    rolled_in: Mapped[List['Enrollments']] = relationship(back_populates="enroll")
    student: Mapped["Students"] = relationship(back_populates="admins_relationships")

    @validates("email")
    def validate_email(self, key, address):
        if "@" not in address:
            return ValueError("Not a valid email Address")
        return address

class Teacher(Base):
    __tablename__ = "teacher"
    teacher_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    first_name = mapped_column(String(10))
    middle_name = mapped_column(String(10))
    last_name = mapped_column(String(10))
    date_joined = mapped_column(TIMESTAMP)
    profile_image = mapped_column(LargeBinary(length=PROFILE_IMAGE_SIZE))
    created_by: Mapped[int] =  mapped_column(ForeignKey("administrator.admin_id"))
    teaches: Mapped[int] = mapped_column(ForeignKey("course.course_id"))
    admin: Mapped['Administrator'] = relationship(back_populates="teachers")
    course_taught: Mapped['Course'] = relationship(back_populates="taught_courses")

class Course(Base):
    __tablename__ = "course"
    course_id: Mapped[int] = mapped_column(primary_key=True)
    course_name: Mapped[str] = mapped_column(String(45))
    course_details: Mapped[str] = mapped_column(String(450))
    created_at = mapped_column(TIMESTAMP)
    created_by: Mapped[int] = mapped_column(ForeignKey("administrator.admin_id"))
    class_taught: Mapped[str] = mapped_column(ForeignKey("class.class_name"))
    schedule = mapped_column(TIMESTAMP)
    prerequisites: Mapped[int] = mapped_column(ForeignKey("course.course_id"))
    admin_courses: Mapped['Administrator'] = relationship(back_populates="courses")
    taught_courses: Mapped['Teacher'] = relationship(back_populates="course_taught")
    class_course: Mapped['Class'] = relationship(back_populates="course_class")
    course_materials: Mapped['CourseMaterials'] = relationship(back_populates="materials_for_course")

class Class(Base):
    __tablename__ = "class"
    class_name = mapped_column(String(12), primary_key=True)
    class_description = mapped_column(String(120))
    course_class: Mapped['Course'] = relationship(back_populates="class_course")
    student: Mapped["Students"] = relationship(back_populates="class_relationships")

class CourseMaterials(Base):
    __tablename__ = "coursematerials"
    material_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name = mapped_column(String(35))
    description = mapped_column(String(120))
    image = mapped_column(LargeBinary(length=PROFILE_IMAGE_SIZE))
    course_id = mapped_column(Integer, ForeignKey("course.course_id"))
    materials_for_course: Mapped['Course'] = relationship(back_populates="course_materials")

class Enrollments(Base):
    __tablename__ = "enrollments"
    enrollments_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    status = mapped_column(Enum("Free", "Joined", "Full"), default="Free")
    capacity: Mapped[int] = mapped_column(Integer)
    signed_by: Mapped[int] = mapped_column(ForeignKey("administrator.admin_id"))
    enroll: Mapped['Administrator'] = relationship(back_populates="rolled_in")
    student: Mapped["Students"] = relationship(back_populates="enroll_relationships")

class Students(Base):
    __tablename__ = "students"
    student_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name = mapped_column(String(10))
    middle_name = mapped_column(String(10))
    last_name = mapped_column(String(10))
    date_joined = mapped_column(TIMESTAMP)
    date_of_birth = mapped_column(TIMESTAMP)
    profile_image = mapped_column(LargeBinary(length=PROFILE_IMAGE_SIZE))
    sex = mapped_column(Enum("Male", "Female"), default="Rather not say")
    enrollments_id: Mapped[int] = mapped_column(ForeignKey("enrollments.enrollments_id"))
    created_by: Mapped[int] = mapped_column(ForeignKey("administrator.admin_id"))
    class_taught: Mapped[int] = mapped_column(ForeignKey("class.class_name"))
    grades: Mapped[int] = mapped_column(ForeignKey("grades.grade_id"))
    enroll_relationships: Mapped['Enrollments'] = relationship(back_populates="student")
    admins_relationships: Mapped['Administrator'] = relationship(back_populates="student")
    class_relationships: Mapped['Class'] = relationship(back_populates="student")
    grades_relationships: Mapped['Grades'] = relationship(back_populates="student")

class Grades(Base):
    __tablename__ = "grades"
    grade_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name = mapped_column(String(20))
    remarks = mapped_column(String(50))
    student_ids: Mapped[int] = mapped_column(Integer, ForeignKey("students.student_id"))
    student: Mapped["Students"] = relationship(back_populates="grades_relationships")

Base.metadata.create_all(engine)