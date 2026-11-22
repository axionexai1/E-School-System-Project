
from datetime import date
from sqlalchemy import and_, or_
from flask import (render_template,request,redirect,url_for,flash)
from flask_login import login_required, current_user
from app.extensions import db
from app.attendance import attendance
from app.models import (Teacher,TeacherSubject,Student,Attendance)


# --------------------------------------------------
# HELPER: GET CURRENT TEACHER
# --------------------------------------------------

def get_current_teacher():

    return Teacher.query.filter_by(
        user_id=current_user.id,
        school_id=current_user.school_id,
        is_active=True
    ).first()


# --------------------------------------------------
# HELPER: GET TEACHER ASSIGNMENTS
# --------------------------------------------------

def get_teacher_assignments(teacher):

    return TeacherSubject.query.filter_by(
        teacher_id=teacher.id,
        school_id=teacher.school_id,
        is_active=True
    ).all()


# --------------------------------------------------
# HELPER: VALIDATE ATTENDANCE DATE
# --------------------------------------------------

def parse_attendance_date(value):

    try:
        selected_date = date.fromisoformat(value)
    except (ValueError, TypeError):
        return None

    # Do not allow future attendance
    if selected_date > date.today():
        return None

    return selected_date


# --------------------------------------------------
# TEACHER ATTENDANCE DASHBOARD
# --------------------------------------------------

@attendance.route("/teacher")
@login_required
def teacher_dashboard():

    teacher = get_current_teacher()

    if not teacher:
        flash("Teacher profile not found.", "danger")
        return redirect(url_for("teachers.dashboard"))

    assignments = get_teacher_assignments(teacher)

    today = date.today()

    today_records = Attendance.query.filter_by(
        school_id=teacher.school_id,
        teacher_id=teacher.id,
        attendance_date=today
    ).count()

    return render_template(
        "teachers/attendance/dashboard.html",
        teacher=teacher,
        assignments=assignments,
        today_records=today_records,
        today=today
    )


# --------------------------------------------------
# TEACHER: MARK ATTENDANCE
# --------------------------------------------------

@attendance.route("/teacher/mark", methods=["GET", "POST"])
@login_required
def mark_attendance():

    teacher = get_current_teacher()

    if not teacher:
        flash("Teacher profile not found.", "danger")
        return redirect(url_for("teachers.dashboard"))

    assignments = get_teacher_assignments(teacher)

    # Selected values
    selected_class_id = request.values.get(
        "class_id",
        type=int
    )

    selected_section_id = request.values.get(
        "section_id",
        type=int
    )

    selected_date = request.values.get(
        "attendance_date",
        date.today().isoformat()
    )

    # Validate date
    attendance_day = parse_attendance_date(selected_date)

    if not attendance_day:

        if request.method == "POST":
            flash(
                "Invalid date. Future dates are not allowed.",
                "danger"
            )
            return redirect(url_for("attendance.mark_attendance"))

        attendance_day = date.today()
        selected_date = attendance_day.isoformat()

        flash("Invalid date selected. Today's date is displayed.", "warning")

    # --------------------------------------------------
    # VERIFY TEACHER ASSIGNMENT
    # --------------------------------------------------

    assignment = None

    if selected_class_id and selected_section_id:

        assignment = TeacherSubject.query.filter_by(
            teacher_id=teacher.id,
            school_id=teacher.school_id,
            class_id=selected_class_id,
            section_id=selected_section_id,
            is_active=True
        ).first()

    # --------------------------------------------------
    # GET STUDENTS
    # --------------------------------------------------

    students = []

    if assignment:

        students = Student.query.filter_by(
            school_id=teacher.school_id,
            class_id=selected_class_id,
            section_id=selected_section_id,
            is_active=True
        ).order_by(
            Student.first_name,
            Student.last_name
        ).all()

    # --------------------------------------------------
    # SAVE ATTENDANCE
    # --------------------------------------------------

    if request.method == "POST":

        if not assignment:

            flash(
                "You are not assigned to this class and section.",
                "danger"
            )

            return redirect(
                url_for("attendance.mark_attendance")
            )

        if not students:

            flash(
                "No active students found in this section.",
                "warning"
            )

            return redirect(
                url_for(
                    "attendance.mark_attendance",
                    class_id=selected_class_id,
                    section_id=selected_section_id,
                    attendance_date=selected_date
                )
            )

        allowed_statuses = {
            "Present",
            "Absent",
            "Late",
            "Leave"
        }

        # Validate every submitted status before changing records
        submitted_data = {}

        for student in students:

            status = request.form.get(
                f"status_{student.id}"
            )

            remarks = request.form.get(
                f"remarks_{student.id}",
                ""
            ).strip()

            if status not in allowed_statuses:

                flash(
                    f"Please select a valid attendance status for "
                    f"{student.first_name}.",
                    "danger"
                )

                return redirect(
                    url_for(
                        "attendance.mark_attendance",
                        class_id=selected_class_id,
                        section_id=selected_section_id,
                        attendance_date=selected_date
                    )
                )

            submitted_data[student.id] = {
                "status": status,
                "remarks": remarks
            }

        # --------------------------------------------------
        # DATABASE TRANSACTION
        # --------------------------------------------------

        try:

            for student in students:

                data = submitted_data[student.id]

                # Find existing attendance for this student/date
                record = Attendance.query.filter_by(
                    student_id=student.id,
                    attendance_date=attendance_day
                ).first()

                if record:

                    # Protect records belonging to another school
                    if record.school_id != teacher.school_id:
                        raise ValueError(
                            "Attendance record belongs to another school."
                        )

                    # Do not silently overwrite another section's record
                    if (
                        record.class_id != selected_class_id
                        or record.section_id != selected_section_id
                    ):
                        raise ValueError(
                            f"{student.first_name} already has attendance "
                            "recorded in another class or section for this date."
                        )

                    # Only update records this teacher marked
                    # or records previously marked by this same user.
                    if (
                        record.teacher_id != teacher.id
                        and record.marked_by_user_id != current_user.id
                    ):
                        raise ValueError(
                            f"Attendance for {student.first_name} "
                            "was already recorded by another user."
                        )

                    record.status = data["status"]
                    record.remarks = data["remarks"]
                    record.teacher_id = teacher.id
                    record.marked_by_user_id = current_user.id

                else:

                    record = Attendance(
                        school_id=teacher.school_id,
                        student_id=student.id,
                        class_id=student.class_id,
                        section_id=student.section_id,
                        teacher_id=teacher.id,
                        marked_by_user_id=current_user.id,
                        attendance_date=attendance_day,
                        status=data["status"],
                        remarks=data["remarks"]
                    )

                    db.session.add(record)

            db.session.commit()

            flash(
                "Student attendance saved successfully!",
                "success"
            )

        except ValueError as error:

            db.session.rollback()

            flash(str(error), "danger")

        except Exception:

            db.session.rollback()

            flash(
                "Unable to save attendance. Please try again.",
                "danger"
            )

        return redirect(
            url_for(
                "attendance.mark_attendance",
                class_id=selected_class_id,
                section_id=selected_section_id,
                attendance_date=selected_date
            )
        )

    # --------------------------------------------------
    # LOAD EXISTING ATTENDANCE
    # --------------------------------------------------

    existing_records = {}

    if students:

        records = Attendance.query.filter_by(
            school_id=teacher.school_id,
            class_id=selected_class_id,
            section_id=selected_section_id,
            attendance_date=attendance_day
        ).filter(
            Attendance.student_id.in_(
                [student.id for student in students]
            )
        ).all()

        existing_records = {
            record.student_id: record
            for record in records
        }

    # --------------------------------------------------
    # REMOVE DUPLICATE CLASS/SECTION ASSIGNMENTS
    # --------------------------------------------------

    unique_assignments = {}

    for item in assignments:

        key = (item.class_id, item.section_id)

        if key not in unique_assignments:
            unique_assignments[key] = item

    class_sections = list(unique_assignments.values())

    # --------------------------------------------------
    # RENDER TEMPLATE
    # --------------------------------------------------

    return render_template(
        "teachers/attendance/mark_attendance.html",
        teacher=teacher,
        assignments=class_sections,
        students=students,
        existing_records=existing_records,
        selected_class_id=selected_class_id,
        selected_section_id=selected_section_id,
        selected_date=selected_date
    )



# --------------------------------------------------
# TEACHER: ATTENDANCE HISTORY
# --------------------------------------------------

@attendance.route("/teacher/history")
@login_required
def attendance_history():

    teacher = get_current_teacher()

    if not teacher:
        flash("Teacher profile not found.", "danger")
        return redirect(url_for("teachers.dashboard"))

    assignments = get_teacher_assignments(teacher)

    selected_class_id = request.args.get("class_id", type=int)
    selected_section_id = request.args.get("section_id", type=int)
    selected_date = request.args.get("attendance_date", "").strip()
    selected_status = request.args.get("status", "").strip()

    allowed_statuses = {"Present", "Absent", "Late", "Leave"}

    # Only include class/section combinations assigned to this teacher
    assignment_conditions = [
        and_(
            Attendance.class_id == item.class_id,
            Attendance.section_id == item.section_id
        )
        for item in assignments
    ]

    records = []

    if assignment_conditions:

        query = Attendance.query.join(
            Student,
            Attendance.student_id == Student.id
        ).filter(
            Attendance.school_id == teacher.school_id,
            or_(*assignment_conditions)
        )

        # Class filter
        if selected_class_id:

            assigned_class_ids = {
                item.class_id for item in assignments
            }

            if selected_class_id not in assigned_class_ids:
                flash("You are not assigned to this class.", "danger")
                return redirect(url_for("attendance.attendance_history"))

            query = query.filter(
                Attendance.class_id == selected_class_id
            )

        # Section filter
        if selected_section_id:

            valid_section = any(
                item.section_id == selected_section_id
                and (
                    not selected_class_id
                    or item.class_id == selected_class_id
                )
                for item in assignments
            )

            if not valid_section:
                flash("You are not assigned to this section.", "danger")
                return redirect(url_for("attendance.attendance_history"))

            query = query.filter(
                Attendance.section_id == selected_section_id
            )

        # Date filter
        if selected_date:

            try:
                history_date = date.fromisoformat(selected_date)

            except ValueError:
                flash("Please select a valid date.", "danger")
                return redirect(url_for("attendance.attendance_history"))

            query = query.filter(
                Attendance.attendance_date == history_date
            )

        # Status filter
        if selected_status:

            if selected_status not in allowed_statuses:
                flash("Invalid attendance status.", "danger")
                return redirect(url_for("attendance.attendance_history"))

            query = query.filter(
                Attendance.status == selected_status
            )

        records = query.order_by(
            Attendance.attendance_date.desc(),
            Student.first_name.asc()
        ).all()

    # Summary for the currently filtered records
    total_records = len(records)

    present_count = sum(
        1 for record in records if record.status == "Present"
    )

    absent_count = sum(
        1 for record in records if record.status == "Absent"
    )

    late_count = sum(
        1 for record in records if record.status == "Late"
    )

    leave_count = sum(
        1 for record in records if record.status == "Leave"
    )

    return render_template(
        "teachers/attendance/attendance_history.html",
        teacher=teacher,
        assignments=assignments,
        records=records,
        selected_class_id=selected_class_id,
        selected_section_id=selected_section_id,
        selected_date=selected_date,
        selected_status=selected_status,
        total_records=total_records,
        present_count=present_count,
        absent_count=absent_count,
        late_count=late_count,
        leave_count=leave_count
    )
