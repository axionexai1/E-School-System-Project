from app.extensions import db
from app.extensions import bcrypt
from flask import jsonify
from flask import render_template, redirect,url_for, flash, request
from flask_login import login_required, current_user
from app.models.student import Student
from app.models.teacher_subject import TeacherSubject
from app.models.teacher import Teacher
from app.models.class_model import Class
from app.models import Timetable
from app.models.section import Section 
from app.models.subject import Subject
from app.models.user import User
from app.models.role import Role
from app.models.student import Student
from sqlalchemy import or_
from . import school_admin
from .forms import ClassForm
from .forms import SectionForm
from .forms import StudentForm
from .forms import TeacherForm
from .forms import TeacherSubjectForm
from .forms import SubjectForm
from .forms import TimetableForm

from datetime import datetime
import secrets
@school_admin.route("/dashboard")
@login_required
def dashboard():

    total_students = Student.query.filter_by(school_id=current_user.school_id).count()

    total_teachers = Teacher.query.filter_by(school_id=current_user.school_id).count()
    total_classes = Class.query.filter_by(school_id=current_user.school_id).count()
    total_sections = Section.query.filter_by(school_id=current_user.school_id).count()
    total_subjects = Subject.query.filter_by(school_id=current_user.school_id).count()
    pending_fees = 0
    return render_template(
    "school_admin/dashboard.html",
    total_students=total_students,
    total_teachers=total_teachers,
    total_classes=total_classes,
    total_sections=total_sections,
    total_subjects=total_subjects,
    pending_fees=pending_fees,
    )
#------------------------
# Classes Management
#______________________------

@school_admin.route("/classes")
@login_required
def manage_classes():

    classes = Class.query.filter_by(school_id=current_user.school_id).order_by(Class.class_name).all()
    return render_template("school_admin/manage_classes.html",classes=classes)

@school_admin.route("/classes/create", methods=["GET", "POST"])
@login_required
def create_class():

    form = ClassForm()

    if form.validate_on_submit():

        existing = Class.query.filter_by(
    school_id=current_user.school_id,
    class_name=form.class_name.data
    ).first()

        if existing:

            flash("Class already exists.","warning")

            return redirect(url_for("school_admin.create_class"))

        new_class = Class(class_name=form.class_name.data,class_code= form.class_code.data,description=form.description.data,
        school_id=current_user.school_id)

        db.session.add(new_class)
        db.session.commit()

        flash("Class created successfully.","success")

        return redirect(
    url_for("school_admin.manage_classes")
    )

    return render_template("school_admin/create_class.html",form=form)


@school_admin.route("/classes/<int:id>")
@login_required
def class_detail(id):

    class_obj = Class.query.filter_by(id=id,school_id=current_user.school_id).first_or_404()

    return render_template("school_admin/class_detail.html",class_obj=class_obj)

@school_admin.route("/classes/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_class(id):

    class_obj = Class.query.filter_by(
    id=id,school_id=current_user.school_id).first_or_404()

    form = ClassForm(obj=class_obj)

    if form.validate_on_submit():

        class_obj.class_name = form.class_name.data
        class_obj.class_code = form.class_code.data
        class_obj.description = form.description.data

        db.session.commit()

        flash("Class updated successfully.","success")

        return redirect(url_for("school_admin.manage_classes"))

    return render_template("school_admin/edit_class.html",form=form,class_obj=class_obj)



@school_admin.route("/classes/<int:id>/delete", methods=["POST"])
@login_required
def delete_class(id):

    class_obj = Class.query.filter_by(
    id=id,school_id=current_user.school_id).first_or_404()

    db.session.delete(class_obj)
    db.session.commit()

    flash("Class deleted successfully.""success")

    return redirect(url_for("school_admin.manage_classes"))
    



# -------------------------------------------
#   ------ Section Management ----------------
# ---------------------------------------------
 # For  Manage Section

@school_admin.route("/manage-sections")
@login_required
def manage_sections():

    sections = Section.query.filter_by(school_id=current_user.school_id).all()
    return render_template(
    "school_admin/manage_sections.html",
    sections=sections
    )

# For Creating Section

@school_admin.route("/create-section", methods=["GET", "POST"])
@login_required
def create_section():

    form = SectionForm()

    classes = Class.query.filter_by(school_id=current_user.school_id,is_active=True).all()
    form.class_id.choices = [(c.id, c.class_name) for c in classes]

    if form.validate_on_submit():

        section = Section(class_id=form.class_id.data,section_name=form.section_name.data,section_code=form.section_code.data,
        description=form.description.data,
        school_id=current_user.school_id
        )

        db.session.add(section)
        db.session.commit()

        flash("Section created successfully!", "success")

        return redirect(
        url_for("school_admin.manage_sections")
        )

    return render_template(
    "school_admin/create_section.html",
    form=form
    )


# For Section Detail 

@school_admin.route("/section/<int:id>")
@login_required
def section_detail(id):

    section = Section.query.filter_by(
    id=id,
    school_id=current_user.school_id
    ).first_or_404()

    return render_template(
    "school_admin/section_detail.html",
    section=section
    )

# For Edit Section 

@school_admin.route("/section/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_section(id):

    section = Section.query.filter_by(id=id,school_id=current_user.school_id).first_or_404()
    form = SectionForm(obj=section)

    classes = Class.query.filter_by(school_id=current_user.school_id,is_active=True).all()
    form.class_id.choices = [(c.id, c.class_name) for c in classes]

    if form.validate_on_submit():

        section.class_id = form.class_id.data
        section.section_name = form.section_name.data
        section.description = form.description.data

        db.session.commit()

        flash("Section updated successfully!", "success")

        return redirect(
        url_for("school_admin.manage_sections")
        )

    return render_template(
    "school_admin/edit_section.html",
    form=form,
    section=section
    )

# For Delete Section

@school_admin.route("/section/<int:id>/delete", methods=["POST"])
@login_required
def delete_section(id):

    section = Section.query.filter_by(id=id,school_id=current_user.school_id).first_or_404()

    db.session.delete(section)
    db.session.commit()

    flash("Section deleted successfully!", "success")

    return redirect(
    url_for("school_admin.manage_sections"))


# For Teacher Management System
# Manage Teacher

@school_admin.route("/manage-teachers")
@login_required
def manage_teachers():

    teachers = Teacher.query.filter_by(school_id=current_user.school_id).order_by(Teacher.created_at.desc()).all()

    return render_template("school_admin/manage_teachers.html",teachers=teachers)


@school_admin.route("/create-teacher", methods=["GET", "POST"])
@login_required
def create_teacher():

    form = TeacherForm()

    # -----------------------------------
    # Load available classes
    # -----------------------------------
    classes = Class.query.filter(
        Class.school_id == current_user.school_id,
        Class.is_active == True,
        Class.class_teacher_id.is_(None)
    ).all()

    form.managed_class_id.choices = [
        (0, "-- No Managed Class --")
    ] + [
        (c.id, c.class_name) for c in classes
    ]

    # -----------------------------------
    # Load available sections
    # -----------------------------------
    sections = Section.query.filter(
        Section.school_id == current_user.school_id,
        Section.is_active == True,
        Section.class_teacher_id.is_(None)
    ).all()

    form.managed_section_id.choices = [
        (0, "-- No Managed Section --")
    ] + [
        (s.id, s.section_name) for s in sections
    ]

    # -----------------------------------
    # Form submission
    # -----------------------------------
    if form.validate_on_submit():

        class_id = form.managed_class_id.data
        section_id = form.managed_section_id.data

        classroom = None
        section = None

        # -----------------------------------
        # Validate selected class
        # -----------------------------------
        if class_id != 0:

            classroom = Class.query.filter_by(
                id=class_id,
                school_id=current_user.school_id,
                is_active=True
            ).first()

            if not classroom:
                flash("Selected class is invalid.", "danger")
                return redirect(url_for("school_admin.create_teacher"))

            if classroom.class_teacher_id is not None:
                flash("This class already has a class teacher.", "danger")
                return redirect(url_for("school_admin.create_teacher"))

        # -----------------------------------
        # Validate selected section
        # -----------------------------------
        if section_id != 0:

            if class_id == 0:
                flash("Please select a class before selecting a section.", "danger")
                return redirect(url_for("school_admin.create_teacher"))

            section = Section.query.filter_by(
                id=section_id,
                class_id=class_id,
                school_id=current_user.school_id,
                is_active=True
            ).first()

            if not section:
                flash("Selected section does not belong to this class.", "danger")
                return redirect(url_for("school_admin.create_teacher"))

            if section.class_teacher_id is not None:
                flash("This section already has a class teacher.", "danger")
                return redirect(url_for("school_admin.create_teacher"))

        # -----------------------------------
        # Check Teacher Role
        # -----------------------------------
        teacher_role = Role.query.filter_by(
            role_name="Teacher"
        ).first()

        if not teacher_role:
            flash("Teacher role not found.", "danger")
            return redirect(url_for("school_admin.manage_teachers"))

        # -----------------------------------
        # Check duplicate email
        # -----------------------------------
        existing_user = User.query.filter(
            (User.email == form.email.data) |
            (User.username == form.email.data)
        ).first()

        if existing_user:
            flash("A user with this email already exists.", "danger")
            return redirect(url_for("school_admin.create_teacher"))

        # -----------------------------------
        # Generate employee number
        # -----------------------------------
        teacher_number = 1

        while Teacher.query.filter_by(
            school_id=current_user.school_id,
            employee_number=f"TCH-{teacher_number:04d}"
        ).first():
            teacher_number += 1

        teacher_id = f"TCH-{teacher_number:04d}"

        # -----------------------------------
        # Create User account
        # -----------------------------------
        username = form.email.data
        temp_password = secrets.token_urlsafe(8)

        user = User(
            full_name=f"{form.first_name.data} {form.last_name.data}",
            username=username,
            email=form.email.data,
            role_id=teacher_role.id,
            school_id=current_user.school_id
        )

        user.set_password(temp_password)

        db.session.add(user)
        db.session.flush()

        # -----------------------------------
        # Create Teacher record
        # -----------------------------------
        teacher = Teacher(
            user_id=user.id,
            school_id=current_user.school_id,
            employee_number=teacher_id,

            first_name=form.first_name.data,
            last_name=form.last_name.data,
            email=form.email.data,
            phone=form.phone.data,
            gender=form.gender.data,

            date_of_birth=form.date_of_birth.data,
            cnic=form.cnic.data,
            address=form.address.data,
            emergency_contact=form.emergency_contact.data,
            blood_group=form.blood_group.data,

            qualification=form.qualification.data,
            experience=form.experience.data,
            joining_date=form.joining_date.data,
            salary=form.salary.data,

            employment_status=form.employment_status.data,
            profile_image=form.profile_image.data,
            notes=form.notes.data
        )

        db.session.add(teacher)
        db.session.flush()

        # -----------------------------------
        # Assign Managed Class
        # -----------------------------------
        if classroom:
            classroom.class_teacher_id = teacher.id

        # -----------------------------------
        # Assign Managed Section
        # -----------------------------------
        if section:
            section.class_teacher_id = teacher.id

        db.session.commit()

        flash("Teacher created successfully!", "success")

        return render_template(
            "school_admin/teacher_created.html",
            teacher=teacher,
            username=username,
            password=temp_password
        )

    return render_template(
        "school_admin/create_teacher.html",
        form=form
    )
# ==========================================
# GET SECTIONS FOR SELECTED CLASS
# ==========================================



@school_admin.route("/get-sections/<int:class_id>")
@login_required
def get_sections_for_class(class_id):

    # Confirm that this class belongs to the logged-in school
    classroom = Class.query.filter_by(
        id=class_id,
        school_id=current_user.school_id,
        is_active=True
    ).first()

    if not classroom:
        return jsonify({"sections": []}), 404

    # Only show active sections that have no class teacher assigned
    sections = Section.query.filter_by(
        class_id=class_id,
        school_id=current_user.school_id,
        is_active=True,
        class_teacher_id=None
    ).order_by(Section.section_name).all()

    return jsonify({
        "sections": [
            {
                "id": section.id,
                "section_name": section.section_name
            }
            for section in sections
        ]
    })




# Teacher detail

@school_admin.route("/teacher/<int:id>")
@login_required
def teacher_detail(id):

    teacher = Teacher.query.get_or_404(id)

    return render_template(
    "school_admin/teacher_detail.html",
    teacher=teacher
    )

# For Edit Teacher 

@school_admin.route("/teacher/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_teacher(id):

    teacher = Teacher.query.get_or_404(id)

    form = TeacherForm(obj=teacher)

    # ----------------------------------
    # 1. Find current section
    # ----------------------------------

    current_section = Section.query.filter_by(
        school_id=current_user.school_id,
        class_teacher_id=teacher.id
    ).first()


    # ----------------------------------
    # 2. Find current class
    # ----------------------------------

    current_class = None

    if current_section:
        current_class = current_section.class_room
    else:
        current_class = Class.query.filter_by(
            school_id=current_user.school_id,
            class_teacher_id=teacher.id
        ).first()


    # ----------------------------------
    # 3. Determine selected class
    # ----------------------------------

    if request.method == "POST":
        selected_class_id = request.form.get(
            "managed_class_id",
            type=int
        )
    else:
        selected_class_id = current_class.id if current_class else 0


    # ----------------------------------
    # 4. Load available classes
    # ----------------------------------

    classes = Class.query.filter_by(
        school_id=current_user.school_id,
        is_active=True
    ).all()

    form.managed_class_id.choices = [
        (0, "-- No Managed Class --")
    ]

    form.managed_class_id.choices += [
        (c.id, c.class_name)
        for c in classes
    ]


    # ----------------------------------
    # 5. Load available sections
    # ----------------------------------

    form.managed_section_id.choices = [
        (0, "-- No Managed Section --")
    ]

    if selected_class_id and selected_class_id != 0:

        sections = Section.query.filter(
            Section.school_id == current_user.school_id,
            Section.class_id == selected_class_id,
            Section.is_active == True,
            db.or_(
                Section.class_teacher_id.is_(None),
                Section.class_teacher_id == teacher.id
            )
        ).order_by(Section.section_name).all()

        form.managed_section_id.choices += [
            (section.id, section.section_name)
            for section in sections
        ]


# ----------------------------------
# 6. Set existing values on GET
# ----------------------------------

    if request.method == "GET":

        form.managed_class_id.data = selected_class_id

        form.managed_section_id.data = (
            current_section.id if current_section else 0
        )

    classes = Class.query.filter_by(is_active=True).all()

    form.managed_class_id.choices = [
    (0, "-- Select Class --")
    ]

    form.managed_class_id.choices += [
    (c.id, c.class_name)
    for c in classes
    ]

    if request.method == "GET":

        managed_class = Class.query.filter_by(class_teacher_id = teacher.id).first()

        if managed_class:
            form.managed_class_id.data = managed_class.id

        else:
            form.managed_class_id.data =0 
        

    if form.validate_on_submit():

            teacher.first_name = form.first_name.data
            teacher.last_name = form.last_name.data
            teacher.email = form.email.data
            teacher.phone = form.phone.data
            teacher.gender = form.gender.data
            teacher.date_of_birth = form.date_of_birth.data
            teacher.qualification = form.qualification.data
            teacher.experience = form.experience.data
            teacher.joining_date = form.joining_date.data
            teacher.address = form.address.data
            teacher.salary = form.salary.data
            new_class_id = form.managed_class_id.data
            
            old_class = Class.query.filter_by(class_teacher_id=teacher.id).first()
            if old_class:
                old_class.class_teacher_id = None

            if new_class_id:
                new_class = Class.query.get(new_class_id)

                if new_class:
                    new_class.class_teacher_id =teacher.id

           
            db.session.commit()

            flash("Teacher updated successfully.", "success")

            return redirect(url_for("school_admin.manage_teachers"))

    return render_template(
    "school_admin/edit_teacher.html",
    form=form,
    teacher=teacher
    )

# Delete Route
@school_admin.route("/teacher/<int:id>/delete", methods=["POST"])
@login_required
def delete_teacher(id):
    teacher = Teacher.query.get_or_404(id)
    # Get the related User account
    user = teacher.user
    # Remove teacher from managed class
    managed_class = Class.query.filter_by(
    class_teacher_id=teacher.id
    ).first()
    if managed_class:
        managed_class.class_teacher_id = None
    # Delete Teacher
    db.session.delete(teacher)
    # Delete User/login account
    if user:
        db.session.delete(user)
    db.session.commit()
    flash("Teacher and login account deleted successfully.", "success")
    return redirect(url_for("school_admin.manage_teachers"))
# For Teacher Subject Management System

@school_admin.route("/manage-teacher-subjects")
@login_required
def manage_teacher_subjects():

    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "").strip()

    query = TeacherSubject.query.filter_by(school_id=current_user.school_id)
    # Search by teacher name
    if search:
        query = query.join(Teacher).filter(or_(Teacher.first_name.ilike(f"%{search}%"),Teacher.last_name.ilike(f"%{search}%")
        )
        )

    teacher_subjects = query.order_by(TeacherSubject.created_at.desc()).paginate(page=page,per_page=10,error_out=False)
    return render_template("school_admin/manage_teacher_subjects.html",teacher_subjects=teacher_subjects,
    search=search)

# Create Subject Teacher

@school_admin.route("/create-teacher-subject", methods=["GET", "POST"])
@login_required
def create_teacher_subject():

    form = TeacherSubjectForm()

    # -----------------------------
    # Populate Teacher Dropdown
    # -----------------------------
    form.teacher_id.choices = [(t.id, f"{t.first_name} {t.last_name}")
    for t in Teacher.query.filter_by(school_id=current_user.school_id
    ).order_by(Teacher.first_name).all()]
    # -----------------------------
    # Populate Class Dropdown
    # -----------------------------
    form.class_id.choices = [(c.id, c.class_name)for c in Class.query.filter_by(
    school_id=current_user.school_id,is_active=True).order_by(Class.class_name).all()]
    # -----------------------------
    # Populate Section Dropdown
    # -----------------------------
    form.section_id.choices = [
    (s.id, s.section_name)for s in Section.query.filter_by(school_id=current_user.school_id
    ).order_by(Section.section_name).all()]
    # -----------------------------
    # Populate Subject Dropdown
    # -----------------------------
    form.subject_id.choices = [
    (s.id, s.subject_name)
    for s in Subject.query.filter_by(
    school_id=current_user.school_id
    ).order_by(Subject.subject_name).all()
    ]

    # -----------------------------
    # Save Assignment
    # -----------------------------
    if form.validate_on_submit():

        # Prevent duplicate assignment
        existing = TeacherSubject.query.filter_by(
        school_id=current_user.school_id,
        teacher_id=form.teacher_id.data,
        class_id=form.class_id.data,
        section_id=form.section_id.data,
        subject_id=form.subject_id.data
        ).first()

        if existing:
            flash(
            "This teacher has already been assigned to this class, section and subject.",
            "warning"
            )

            return redirect(
            url_for("school_admin.create_teacher_subject")
            )

        teacher_subject = TeacherSubject(
        school_id=current_user.school_id,
        teacher_id=form.teacher_id.data,
        class_id=form.class_id.data,
        section_id=form.section_id.data,
        subject_id=form.subject_id.data,
        academic_year=form.academic_year.data,
        is_active=bool(form.is_active.data)
        )

        db.session.add(teacher_subject)
        db.session.commit()

        flash(
        "Teacher subject assigned successfully.",
        "success"
        )

        return redirect(
        url_for("school_admin.manage_teacher_subjects")
        )

    return render_template(
    "school_admin/create_teacher_subject.html",
    form=form
    )

 
# For Detail Teacher Subject 
@school_admin.route("/teacher-subject/<int:id>")
@login_required
def teacher_subject_detail(id):

    teacher_subject = TeacherSubject.query.filter_by(
    id=id,
    school_id=current_user.school_id
    ).first_or_404()

    return render_template(
    "school_admin/teacher_subject_detail.html",
    teacher_subject=teacher_subject
    )

# For Edit Teacher Subject 

@school_admin.route(
"/teacher-subject/<int:id>/edit",
methods=["GET", "POST"]
)
@login_required
def edit_teacher_subject(id):

    teacher_subject = TeacherSubject.query.filter_by(
    id=id,
    school_id=current_user.school_id
    ).first_or_404()

    form = TeacherSubjectForm(obj=teacher_subject)

    # Teacher Dropdown
    form.teacher_id.choices = [
    (t.id, f"{t.first_name} {t.last_name}")
    for t in Teacher.query.filter_by(
    school_id=current_user.school_id
    ).order_by(Teacher.first_name).all()
    ]

    # Class Dropdown
    form.class_id.choices = [
    (c.id, c.class_name)
    for c in Class.query.filter_by(
    school_id=current_user.school_id,
    is_active=True
    ).order_by(Class.class_name).all()
    ]

    # Section Dropdown
    form.section_id.choices = [
    (s.id, s.section_name)
    for s in Section.query.filter_by(
    school_id=current_user.school_id
    ).order_by(Section.section_name).all()
    ]

    # Subject Dropdown
    form.subject_id.choices = [
    (s.id, s.subject_name)
    for s in Subject.query.filter_by(
    school_id=current_user.school_id
    ).order_by(Subject.subject_name).all()
    ]

    if form.validate_on_submit():

        teacher_subject.teacher_id = form.teacher_id.data
        teacher_subject.class_id = form.class_id.data
        teacher_subject.section_id = form.section_id.data
        teacher_subject.subject_id = form.subject_id.data
        teacher_subject.academic_year = form.academic_year.data
        teacher_subject.is_active = bool(form.is_active.data)

        db.session.commit()

        flash(
        "Teacher Subject updated successfully.",
        "success"
        )

        return redirect(
        url_for("school_admin.manage_teacher_subjects")
        )

    return render_template(
    "school_admin/edit_teacher_subject.html",
    form=form,
    teacher_subject=teacher_subject
    )



# For Delete Teacher Subject 
@school_admin.route(
"/teacher-subject/<int:id>/delete",
methods=["POST"]
)
@login_required
def delete_teacher_subject(id):

    teacher_subject = TeacherSubject.query.filter_by(
    id=id,
    school_id=current_user.school_id
    ).first_or_404()

    db.session.delete(teacher_subject)
    db.session.commit()

    flash(
    "Teacher Subject deleted successfully.",
    "success"
    )

    return redirect(
    url_for("school_admin.manage_teacher_subjects")
    )



# -------------------------------------------
#   ------ Subject Management ----------------
# ---------------------------------------------

@school_admin.route("/manage-subjects")

@login_required

def manage_subjects():
    page = request.args.get("page", 1, type=int)
    search = request.args.get("search", "", type=str)
    query = Subject.query.filter_by(school_id=current_user.school_id)
    if search:
        query = query.filter( Subject.subject_name.ilike(f"%{search}%"))

    subjects = query.order_by(Subject.subject_name.asc()).paginate(
        page=page,
        per_page=10,
        error_out=False
    )
    return render_template( "school_admin/manage_subjects.html",subjects=subjects,
        search=search )

# For Creating Subject
@school_admin.route("/create-subject", methods=["GET", "POST"])

@login_required

def create_subject():

    form = SubjectForm()
    if form.validate_on_submit():

        # Check duplicate Subject Name

        existing_name = Subject.query.filter_by(
            school_id=current_user.school_id,
            subject_name=form.subject_name.data.strip()
        ).first()

        if existing_name:

            flash("A subject with this name already exists.","danger")
            return render_template("school_admin/create_subject.html",form=form)

        # Check duplicate Subject Code

        existing_code = Subject.query.filter_by( school_id=current_user.school_id,subject_code=form.subject_code.data.strip()
        ).first()

        if existing_code:

            flash("A subject with this code already exists.","danger" )
            return render_template( "school_admin/create_subject.html", form=form)
        # Create Subject
        subject = Subject(
            school_id=current_user.school_id,
            subject_name=form.subject_name.data.strip(),
            subject_code=form.subject_code.data.strip(),
            description=form.description.data.strip()
            if form.description.data else None,
            is_active=bool(form.is_active.data)
        )
        db.session.add(subject)
        db.session.commit()
        flash("Subject created successfully.","success")
        return redirect(url_for("school_admin.manage_subjects"))

    return render_template("school_admin/create_subject.html",form=form)



@school_admin.route("/subject/<int:id>")
@login_required
def subject_detail(id):
    subject = Subject.query.filter_by(id=id,school_id=current_user.school_id
    ).first_or_404()
    return render_template("school_admin/subject_detail.html",subject=subject )


@school_admin.route( "/subject/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_subject(id):
    subject = Subject.query.filter_by(id=id,school_id=current_user.school_id).first_or_404()
    form = SubjectForm(obj=subject)
    if form.validate_on_submit():
        # Check duplicate subject name
        existing_name = Subject.query.filter(Subject.id != subject.id,Subject.school_id == current_user.school_id,
            Subject.subject_name == form.subject_name.data.strip()).first()
        if existing_name:
            flash("Subject name already exists.","danger")
            return render_template("school_admin/edit_subject.html",form=form,subject=subject)
        # Check duplicate subject code
        existing_code = Subject.query.filter(
            Subject.id != subject.id,
            Subject.school_id == current_user.school_id,
            Subject.subject_code == form.subject_code.data.strip()
        ).first()
        if existing_code:
            flash("Subject code already exists.","danger")
            return render_template("school_admin/edit_subject.html",form=form,subject=subject)
        subject.subject_name = form.subject_name.data.strip()
        subject.subject_code = form.subject_code.data.strip()
        subject.description = (
            form.description.data.strip()
            if form.description.data
            else None
        )
        subject.is_active = bool(form.is_active.data)
        db.session.commit()
        flash("Subject updated successfully.","success")
        return redirect(url_for("school_admin.manage_subjects"))

    return render_template("school_admin/edit_subject.html",form=form,subject=subject)




@school_admin.route("/subject/<int:id>/delete",methods=["POST"])
@login_required
def delete_subject(id):
    subject = Subject.query.filter_by(id=id,school_id=current_user.school_id
    ).first_or_404()
    db.session.delete(subject)
    db.session.commit()
    flash("Subject deleted successfully.","success")
    return redirect(url_for("school_admin.manage_subjects"))





# -------------------------------------------
#   ------ Student Management System ----------------
# ---------------------------------------------
 # For  Manage Section

@school_admin.route("/create-student", methods=["GET", "POST"])
@login_required
def create_student():

    form = StudentForm()

    # Get current school
    school_id = current_user.school_id

    # -----------------------------
    # Populate Class dropdown
    # -----------------------------
    classes = Class.query.filter_by(
    school_id=school_id,
    is_active=True
    ).all()

    form.class_id.choices = [
    (c.id, c.class_name)
    for c in classes
    ]

    # -----------------------------
    # Populate Section dropdown
    # -----------------------------
    sections = Section.query.filter_by(
    school_id=school_id
    ).all()

    form.section_id.choices = [
    (s.id, s.section_name)
    for s in sections
    ]

    # -----------------------------
    # POST
    # -----------------------------
    if form.validate_on_submit():

        try:

            # =====================================
            # 1. Check if email already exists
            # =====================================

            existing_user = User.query.filter_by(
            email=form.email.data
            ).first()

            if existing_user:
                flash("A user with this email already exists.", "danger")
                return render_template(
                "school_admin.create_student.html",
                form=form
                )

            # =====================================
            # 2. Get Student Role
            # =====================================

            student_role = Role.query.filter_by(
            role_name="Student"
            ).first()

            if not student_role:
                flash("Student role was not found.", "danger")
                return render_template(
                "school_admin.create_student.html",
                form=form
                )

            # =====================================
            # 3. Generate Student Password
            # =====================================

            generated_password = form.admission_number.data

            # =====================================
            # 4. Create User
            # =====================================

            user = User(
            full_name=f"{form.first_name.data} {form.last_name.data}",

            username=form.email.data,

            email=form.email.data,

            role_id=student_role.id,

            school_id=school_id,

            is_active=True,

            is_verified=False
            )

            # Hash password
            user.password_hash = bcrypt.generate_password_hash(
            generated_password
            ).decode("utf-8")

            db.session.add(user)

            # Get user.id
            db.session.flush()

            # =====================================
            # 5. Create Student
            # =====================================

            student = Student(

            # User relationship
            user_id=user.id,

            # School
            school_id=school_id,

            # Personal Information
            first_name=form.first_name.data,
            last_name=form.last_name.data,

            gender=form.gender.data,

            date_of_birth=form.date_of_birth.data,

            phone=form.phone.data,

            address=form.address.data,

            # Academic Information
            admission_number=form.admission_number.data,

            roll_number=form.roll_number.data,

            class_id=form.class_id.data,

            section_id=form.section_id.data,

            admission_date=form.admission_date.data,
            cnic = form.cnic.data,

            # Guardian
            guardian_name=form.guardian_name.data,

            guardian_phone=form.guardian_phone.data
            )

            db.session.add(student)

            # =====================================
            # 6. Commit Everything
            # =====================================

            db.session.commit()

            print("STUDENT CREATED SUCCESSFULLY!")

            # =====================================
            # 7. Show Credentials Page
            # =====================================

            return render_template(
            "school_admin/student_credentials.html",

            student=student,

            email=user.email,

            password=generated_password
            )

        except Exception as e:

            db.session.rollback()

            print("ERROR CREATING STUDENT:", e)

            flash(
            "An error occurred while creating the student.",
            "danger"
            )

            return render_template(
            "school_admin/create_student.html",
            form=form
            )

    return render_template(
    "school_admin/create_student.html",
    form=form
    )

@school_admin.route("/manage-students")
@login_required
def manage_students():

    students = Student.query.filter_by(
    school_id=current_user.school_id
    ).order_by(
    Student.id.desc()
    ).all()

    return render_template(
    "school_admin/manage_students.html",
    students=students
    )


@school_admin.route("/student/<int:id>")
@login_required
def student_detail(id):

    student = Student.query.filter_by(
    id=id,
    school_id=current_user.school_id
    ).first_or_404()
    print("CNIC: ", student.cnic)
    return render_template(
    "school_admin/student_detail.html",
    student=student
    )

@school_admin.route("/student/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_student(id):

    student = Student.query.filter_by(
    id=id,
    school_id=current_user.school_id
    ).first_or_404()

    form = StudentForm(obj=student)

    # --------------------------------------------------
    # Classes
    # --------------------------------------------------

    classes = Class.query.filter_by(
    school_id=current_user.school_id,
    is_active=True
    ).all()

    form.class_id.choices = [
    (0, "-- Select Class --")
    ] + [
    (c.id, c.class_name)
    for c in classes
    ]

    # --------------------------------------------------
    # Sections
    # --------------------------------------------------

    sections = Section.query.filter_by(
    school_id=current_user.school_id
    ).all()

    form.section_id.choices = [
    (0, "-- Select Section --")
    ] + [
    (s.id, s.section_name)
    for s in sections
    ]

    # --------------------------------------------------
    # Submit
    # --------------------------------------------------

    if form.validate_on_submit():

    # ----------------------------------------------
    # Check duplicate email
    # ----------------------------------------------

        existing_user = User.query.filter(
        User.email == form.email.data.strip().lower(),
        User.id != student.user_id
        ).first()

        if existing_user:

            flash(
            "This email is already being used by another user.",
            "danger"
            )

            return render_template(
            "school_admin/edit_student.html",
            form=form,
            student=student
            )

    # ----------------------------------------------
    # Check duplicate admission number
    # ----------------------------------------------

        existing_student = Student.query.filter(
        Student.admission_number ==
        form.admission_number.data.strip(),
        Student.id != student.id,
        Student.school_id ==current_user.school_id).first()
        if existing_student:
            flash(
            "This admission number already exists.",
            "danger"
            )
            return render_template(
            "school_admin/edit_student.html",
            form=form,
            student=student
            )

    # ----------------------------------------------
    # Update User
    # ----------------------------------------------

        user = student.user

        email = form.email.data.strip().lower()

        user.email = email
        user.username = email

        # ----------------------------------------------
        # Update Student
        # ----------------------------------------------

        student.first_name = form.first_name.data.strip()
        student.last_name = form.last_name.data.strip()

        student.email = email

        student.phone = (
        form.phone.data.strip()
        if form.phone.data
        else None
        )

        student.gender = form.gender.data

        student.date_of_birth = form.date_of_birth.data

        student.cnic = (
        form.cnic.data.strip()
        if form.cnic.data
        else None
        )

        student.admission_number = (
        form.admission_number.data.strip()
        )

        student.roll_number = (
        form.roll_number.data.strip()
        if form.roll_number.data
        else None
        )
        if request.method=="GET":
            student.class_id = form.class_id.data
            student.section_id = form.section_id.data
        student.admission_date = form.admission_date.data
        student.guardian_name = (
        form.guardian_name.data.strip()
        if form.guardian_name.data
        else None
        )

        student.guardian_phone = (
        form.guardian_phone.data.strip()
        if form.guardian_phone.data
        else None
        )

        student.address = (
        form.address.data.strip()
        if form.address.data
        else None
        )

        # ----------------------------------------------
        # Save
        # ----------------------------------------------

        try:

            db.session.commit()
            flash("Student updated successfully.","success")
            return redirect(url_for("school_admin.student_detail",id=student.id))
        except Exception as e:
            db.session.rollback()
            print("ERROR UPDATING STUDENT:", e)
            flash("An error occurred while updating the student.","danger")

    return render_template("school_admin/edit_student.html",form=form,student=student)






@school_admin.route("/student/<int:id>/delete", methods=["POST"])
@login_required
def delete_student(id):

        student = Student.query.filter_by(
        id=id,
        school_id=current_user.school_id
        ).first_or_404()

        try:

            db.session.delete(student)

            db.session.commit()

            flash(
            "Student deleted successfully.",
            "success"
            )

        except Exception as e:

            db.session.rollback()

            print("ERROR DELETING STUDENT:", e)

            flash(
            "Unable to delete student.",
            "danger"
            )

        return redirect(
        url_for("school_admin.manage_students")
        )





# -------------------------------------------
#   ------ TimeTable Management System ----------------
# ---------------------------------------------

@school_admin.route("/create-timetable", methods=["GET", "POST"])
@login_required
def create_timetable():

    teacher_id = request.args.get("teacher_id", type=int)
    teacher = None
    if teacher_id:
        teacher = Teacher.query.get_or_404(teacher_id)
        form = TimetableForm()
        form.teacher_id.data = teacher.id
    else:
        form = TimetableForm()

    # ----------------------------------
    # Load dropdown choices
    # ----------------------------------

    form.class_id.choices = [
    (c.id, c.class_name)
    for c in Class.query.order_by(Class.class_name).all()
    ]

    form.section_id.choices = [
    (s.id, s.section_name)
    for s in Section.query.order_by(Section.section_name).all()
    ]

    form.subject_id.choices = [
    (s.id, s.subject_name)
    for s in Subject.query.order_by(Subject.subject_name).all()
    ]

    form.teacher_id.choices = [
    (
    t.id,
    f"{t.first_name} {t.last_name}"
    )
    for t in Teacher.query.order_by(Teacher.first_name).all()
    ]

    # ----------------------------------
    # Specific Teacher
    # ----------------------------------

    teacher = None

    if teacher_id:

        teacher = Teacher.query.filter_by(
        id=teacher_id,
        school_id=current_user.school_id
        ).first_or_404()

        # Automatically select this teacher
        form.teacher_id.data = teacher.id

    # ----------------------------------
    # Submit
    # ----------------------------------

    if form.validate_on_submit():

        try:

            timetable = Timetable(
                school_id=current_user.school_id,

                class_id=form.class_id.data,
                section_id=form.section_id.data,
                subject_id=form.subject_id.data,

                # Use selected/specific teacher
                teacher_id=(
                teacher.id
                if teacher
                else form.teacher_id.data
                ),

                day_of_week=form.day_of_week.data,
                start_time=form.start_time.data,
                end_time=form.end_time.data,

                room_number=form.room.data,
                academic_year=form.academic_year.data
                )

            db.session.add(timetable)
            db.session.commit()

            flash(
            "Timetable created successfully.",
            "success"
            )

        # Return to specific teacher timetable
            if teacher:
                return redirect(
                url_for(
                "school_admin.teacher_timetable",
                teacher_id=teacher.id
                )
                )

            return redirect(
                url_for("school_admin.manage_timetable")
                )

        except Exception as e:

            db.session.rollback()

            print("ERROR CREATING TIMETABLE:", e)

            flash(
            "An error occurred while creating the timetable.",
            "danger"
            )

    return render_template(
    "school_admin/timetable/create_timetable.html",
    form=form,
    teacher=teacher
    )





@school_admin.route("/manage-timetable")
@login_required
def manage_timetable():

    timetables = Timetable.query.filter_by(
    school_id=current_user.school_id
    ).order_by(
    Timetable.day_of_week,
    Timetable.start_time
    ).all()

    return render_template(
    "school_admin/timetable/manage_timetable.html",
    timetables=timetables
    )



@school_admin.route("/timetable/<int:id>")
@login_required
def timetable_detail(id):

    timetable = Timetable.query.filter_by(
    id=id,
    school_id=current_user.school_id
    ).first_or_404()

    return render_template(
    "school_admin/timetable/timetable_detail.html",
    timetable=timetable
    )




@school_admin.route("/timetable/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_timetable(id):

    timetable = Timetable.query.filter_by(
    id=id,
    school_id=current_user.school_id
    ).first_or_404()

    form = TimetableForm(obj=timetable)

    # ----------------------------------
    # Load dropdown choices
    # ----------------------------------

    form.class_id.choices = [
    (c.id, c.class_name)
    for c in Class.query.order_by(Class.class_name).all()
    ]

    form.section_id.choices = [
    (s.id, s.section_name)
    for s in Section.query.order_by(Section.section_name).all()
    ]

    form.subject_id.choices = [
    (s.id, s.subject_name)
    for s in Subject.query.order_by(Subject.subject_name).all()
    ]

    form.teacher_id.choices = [
    (
    t.id,
    f"{t.first_name} {t.last_name}"
    )
    for t in Teacher.query.order_by(Teacher.first_name).all()
    ]

    if form.validate_on_submit():

        try:

            timetable.class_id = form.class_id.data
            timetable.section_id = form.section_id.data
            timetable.subject_id = form.subject_id.data
            timetable.teacher_id = form.teacher_id.data

            timetable.day_of_week = form.day_of_week.data
            timetable.start_time = form.start_time.data
            timetable.end_time = form.end_time.data

            timetable.room_number = form.room.data

            db.session.commit()

            flash(
            "Timetable updated successfully.",
            "success"
            )

            return redirect(
            url_for(
            "school_admin.manage_timetable"
            )
            )

        except Exception as e:

            db.session.rollback()

            print("ERROR UPDATING TIMETABLE:", e)

            flash(
            "An error occurred while updating the timetable.",
            "danger"
            )

    return render_template(
    "school_admin/timetable/edit_timetable.html",
    form=form,
    timetable=timetable
    )




@school_admin.route(
"/timetable/<int:id>/delete",
methods=["POST"]
)
@login_required
def delete_timetable(id):

    timetable = Timetable.query.filter_by(
    id=id,
    school_id=current_user.school_id
    ).first_or_404()
    try:
        db.session.delete(timetable)
        db.session.commit()
        flash(
        "Timetable deleted successfully.",
        "success"
        )
    except Exception as e:
        db.session.rollback()
        print("ERROR DELETING TIMETABLE:", e)
        flash(
        "An error occurred while deleting the timetable.",
        "danger"
        )
    return redirect(
    url_for("school_admin.manage_timetable")
    )
# for Assigning Time Table to teacher

@school_admin.route("/manage-timetabe/teachers")
@login_required
def timetable_teachers():
    teachers = Teacher.query.filter_by(school_id =current_user.school_id).all()

    return render_template("school_admin/timetable/teachers.html", teachers=teachers)

# for View Timetable of concern teacher
@school_admin.route("/manage-timetable/teacher/<int:teacher_id>")
@login_required
def teacher_timetable(teacher_id):

    teacher = Teacher.query.filter_by(
    id=teacher_id,
    school_id=current_user.school_id
    ).first_or_404()

    timetables = Timetable.query.filter_by(
    teacher_id=teacher.id,
    school_id=current_user.school_id,
    is_active=True
    ).order_by(
    Timetable.day_of_week,
    Timetable.start_time
    ).all()

    return render_template(
    "school_admin/timetable/teacher_timetable.html",
    teacher=teacher,
    timetables=timetables
    )