from fastapi import APIRouter, Depends
from app.dependencies import get_current_user
from app.database import get_database

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/student")
async def get_student_dashboard(current_user: dict = Depends(get_current_user)):
    return {
        "student": {
            "name": current_user.get("name", "Aditya Patil"),
            "roll_no": current_user.get("roll_no", "23"),
            "division": current_user.get("division", "SE-A"),
            "department": "Computer Department"
        },
        "overall_percentage": 85.0,
        "todays_lectures_count": 3,
        "completed_lectures_count": 2,
        "present_today_count": 2,
        "absent_today_count": 1,
        "subject_attendance": [
            {
                "code": "STE",
                "name": "Software Engineering",
                "percentage": 85,
                "present": 36,
                "absent": 6,
                "late": 2
            },
            {
                "code": "CLC",
                "name": "Cloud Computing",
                "percentage": 92,
                "present": 37,
                "absent": 3,
                "late": 0
            },
            {
                "code": "OSY",
                "name": "Operating System",
                "percentage": 78,
                "present": 38,
                "absent": 8,
                "late": 2
            }
        ],
        "todays_schedule": [
            {"subject_code": "STE", "subject_name": "Software Engineering", "time": "10:00 AM - 11:00 AM", "status": "PRESENT"},
            {"subject_code": "CLC", "subject_name": "Cloud Computing", "time": "11:15 AM - 12:15 PM", "status": "PRESENT"},
            {"subject_code": "OSY", "subject_name": "Operating System", "time": "01:15 PM - 02:15 PM", "status": "ABSENT"}
        ],
        "recent_attendance": [
            {"subject": "STE", "date": "14 May 2024", "status": "PRESENT"},
            {"subject": "CLC", "date": "14 May 2024", "status": "PRESENT"},
            {"subject": "OSY", "date": "13 May 2024", "status": "PRESENT"},
            {"subject": "STE", "date": "13 May 2024", "status": "ABSENT"}
        ],
        "low_attendance_warning": {
            "show": True,
            "message": "Your attendance in OSY is below 75%. Please improve your attendance."
        }
    }

@router.get("/teacher")
async def get_teacher_dashboard(current_user: dict = Depends(get_current_user)):
    return {
        "teacher": {
            "name": current_user.get("name", "Prof. Rohit Sharma"),
            "department": "Computer Department"
        },
        "todays_lectures": 3,
        "active_lecture": 1,
        "total_students": 60,
        "present_today": 45,
        "absent_today": 15,
        "todays_schedule": [
            {"subject_code": "STE", "subject_name": "Software Engineering", "time": "10:00 AM - 11:00 AM", "status": "ACTIVE"},
            {"subject_code": "CLC", "subject_name": "Cloud Computing", "time": "11:15 AM - 12:15 PM", "status": "UPCOMING"},
            {"subject_code": "OSY", "subject_name": "Operating System", "time": "01:15 PM - 02:15 PM", "status": "UPCOMING"}
        ],
        "subject_overview": [
            {"code": "STE", "name": "Software Engineering", "percentage": 85},
            {"code": "CLC", "name": "Cloud Computing", "percentage": 92},
            {"code": "OSY", "name": "Operating System", "percentage": 78}
        ]
    }

@router.get("/admin")
async def get_admin_dashboard(current_user: dict = Depends(get_current_user)):
    return {
        "department": "Computer Department",
        "total_students": 60,
        "total_teachers": 6,
        "total_subjects": 3,
        "total_divisions": 2,
        "todays_lectures": 5,
        "todays_attendance_count": 52,
        "todays_attendance_percentage": 86.67,
        "low_attendance_students": 8,
        "average_attendance": 85.23,
        "subject_wise_attendance": [
            {"code": "STE", "percentage": 85},
            {"code": "CLC", "percentage": 92},
            {"code": "OSY", "percentage": 78}
        ],
        "trend_data": [
            {"date": "8 May", "attendance": 82},
            {"date": "9 May", "attendance": 88},
            {"date": "10 May", "attendance": 85},
            {"date": "11 May", "attendance": 90},
            {"date": "12 May", "attendance": 84},
            {"date": "13 May", "attendance": 87},
            {"date": "14 May", "attendance": 86.67}
        ]
    }

@router.get("/cr")
async def get_cr_dashboard(current_user: dict = Depends(get_current_user)):
    return {
        "department": "Computer Department",
        "division": "SE-A",
        "total_students": 60,
        "present_today": 45,
        "absent_today": 15,
        "attendance_percentage": 75.0,
        "active_subject": "STE - Software Engineering"
    }
