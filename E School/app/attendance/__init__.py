from flask import Blueprint

attendance = Blueprint(
    "attendance",
    __name__,
    url_prefix="/attendance"
)

print("1. Attendance blueprint created")

from app.attendance import routes

print("2. Attendance routes imported")