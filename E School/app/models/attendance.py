
from datetime import datetime
from app.extensions import db


class Attendance(db.Model):
    __tablename__ = "attendances"

    id = db.Column(db.Integer, primary_key=True)

    # School and student information
    school_id = db.Column(
        db.Integer,
        db.ForeignKey("schools.id"),
        nullable=False
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.id"),
        nullable=False
    )

    class_id = db.Column(
        db.Integer,
        db.ForeignKey("classes.id"),
        nullable=False
    )

    section_id = db.Column(
        db.Integer,
        db.ForeignKey("sections.id"),
        nullable=False
    )

    # Teacher is optional because a School Admin may mark attendance
    teacher_id = db.Column(
        db.Integer,
        db.ForeignKey("teachers.id"),
        nullable=True
    )

    # The actual user who marked the attendance
    marked_by_user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    attendance_date = db.Column(db.Date, nullable=False)

    status = db.Column(
        db.String(20),
        nullable=False,
        default="Present"
    )

    remarks = db.Column(db.String(255), nullable=True)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    # Relationships
    students = db.relationship(
        "Student",
        back_populates="attendances"
    )

    teacher = db.relationship(
        "Teacher",
        back_populates="attendances"
    )

    marked_by = db.relationship(
        "User",
        foreign_keys=[marked_by_user_id]
    )

    school = db.relationship(
        "School",
        back_populates="attendances"
    )

    class_room = db.relationship(
        "Class",
        back_populates="attendances"
    )

    section = db.relationship(
        "Section",
        back_populates="attendances"
    )

    # One attendance record per student per date
    __table_args__ = (
        db.UniqueConstraint(
            "student_id",
            "attendance_date",
            name="uq_student_attendance"
        ),
        db.CheckConstraint(
            "status IN ('Present', 'Absent', 'Late', 'Leave')",
            name="ck_attendance_status"
        ),
    )

    def __repr__(self):
        return (
            f"<Attendance Student={self.student_id} "
            f"Date={self.attendance_date} "
            f"Status={self.status}>"
        )
