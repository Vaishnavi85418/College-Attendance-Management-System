from fastapi import APIRouter, Depends, Query
from app.dependencies import get_current_user
from typing import Optional

router = APIRouter(prefix="/api/reports", tags=["Reports"])

@router.get("/daily")
async def get_daily_report(date: Optional[str] = None, current_user: dict = Depends(get_current_user)):
    return {
        "date": date or "2024-05-14",
        "department": "Computer Department",
        "total_lectures": 3,
        "records": [
            {"roll_no": "01", "student_name": "Aditya Patil", "division": "SE-A", "STE": "PRESENT", "CLC": "PRESENT", "OSY": "ABSENT", "overall_today": "66.7%"},
            {"roll_no": "02", "student_name": "Sakshi More", "division": "SE-A", "STE": "PRESENT", "CLC": "PRESENT", "OSY": "PRESENT", "overall_today": "100%"},
            {"roll_no": "03", "student_name": "Omkar Jadhav", "division": "SE-A", "STE": "LATE", "CLC": "PRESENT", "OSY": "PRESENT", "overall_today": "100%"},
            {"roll_no": "04", "student_name": "Rohan Deshmukh", "division": "SE-A", "STE": "ABSENT", "CLC": "ABSENT", "OSY": "ABSENT", "overall_today": "0%"},
            {"roll_no": "05", "student_name": "Pooja Kumbhar", "division": "SE-A", "STE": "PRESENT", "CLC": "PRESENT", "OSY": "PRESENT", "overall_today": "100%"}
        ]
    }

@router.get("/monthly")
async def get_monthly_report(month: Optional[str] = "May 2024", current_user: dict = Depends(get_current_user)):
    return {
        "month": month,
        "department": "Computer Department",
        "summary": [
            {"roll_no": "01", "student_name": "Aditya Patil", "total_conducted": 50, "present": 42, "absent": 6, "late": 2, "percentage": 85.0},
            {"roll_no": "02", "student_name": "Sakshi More", "total_conducted": 50, "present": 47, "absent": 3, "late": 0, "percentage": 94.0},
            {"roll_no": "03", "student_name": "Omkar Jadhav", "total_conducted": 50, "present": 40, "absent": 8, "late": 2, "percentage": 80.0},
            {"roll_no": "04", "student_name": "Rohan Deshmukh", "total_conducted": 50, "present": 32, "absent": 18, "late": 0, "percentage": 64.0},
            {"roll_no": "05", "student_name": "Pooja Kumbhar", "total_conducted": 50, "present": 44, "absent": 5, "late": 1, "percentage": 88.0}
        ]
    }
