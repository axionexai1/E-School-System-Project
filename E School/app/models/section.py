from datetime import datetime
from app.extensions import db


class Section(db.Model):
    __tablename__ = "sections"

    # ---------------------------------
    # Primary Key
    # ---------------------------------
    id = db.Column(db.Integer, primary_key=True)
    # ---------------------------------
    # Relationships
    # ---------------------------------

   
    # School
    school_id = db.Column(db.Integer,db.ForeignKey("schools.id"),nullable=False)
    # Class
    class_id = db.Column(db.Integer,db.ForeignKey("classes.id"),nullable=False)

    # Section Information
    # ---------------------------------
    section_name = db.Column(db.String(20),nullable=False)
    section_code = db.Column(db.String(20),nullable=False)
    description = db.Column(db.Text,nullable=True)
    # Class Teacher
    class_teacher_id = db.Column(db.Integer,db.ForeignKey("teachers.id"),unique=True,nullable=True)
    # ---------------------------------
    # Status
    # ---------------------------------
    is_active = db.Column(db.Boolean,default=True)
    # ---------------------------------
    # Timestamps
    # ---------------------------------
    created_at = db.Column(db.DateTime,default=datetime.utcnow)
    updated_at = db.Column(db.DateTime,default=datetime.utcnow,onupdate=datetime.utcnow)
    # ---------------------------------
    # Relationships
    # ---------------------------------
    class_teacher = db.relationship("Teacher",foreign_keys=[class_teacher_id],back_populates="managed_section",uselist=False)
    school = db.relationship("School",back_populates="sections")
    class_room = db.relationship("Class",back_populates="sections")
    exams = db.relationship("Exam",back_populates="sections")
    timetables = db.relationship("Timetable",back_populates="section",cascade="all, delete-orphan")
    assignments = db.relationship("Assignment",back_populates="sections",cascade="all, delete-orphan")
    teacher_subjects = db.relationship("TeacherSubject", back_populates = "section", cascade="all, delete-orphan")
    students = db.relationship("Student",back_populates="section",cascade="all, delete-orphan")
    results = db.relationship("Result",back_populates="section",cascade="all, delete-orphan")
    attendances = db.relationship("Attendance", back_populates="section", lazy=True)
    # ---------------------------------
    # String Representation
    # ---------------------------------

    def __repr__(self):
        return f"<Section {self.section_name}>"
