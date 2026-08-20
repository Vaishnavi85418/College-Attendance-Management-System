from fastapi import APIRouter, HTTPException, status, Depends
from typing import List
import uuid
from app.schemas.all_schemas import StudentSchema, StudentCreate, StudentUpdate
from app.security import get_password_hash
from app.database import get_database
from app.dependencies import get_current_user, require_roles

router = APIRouter(prefix="/api/students", tags=["Students"])

@router.get("")
async def get_students(current_user: dict = Depends(get_current_user)):
    db = get_database()
    cursor = db["users"].find({"role": {"$in": ["STUDENT", "CR"]}})
    users = await cursor.to_list(length=1000)
    
    result = []
    for u in users:
        result.append({
            "student_id": str(u.get("_id", u.get("id", ""))),
            "name": u.get("name"),
            "email": u.get("email"),
            "roll_no": u.get("roll_no", "01"),
            "division": u.get("division", "SE-A"),
            "department": u.get("department", "Computer Department"),
            "semester": u.get("semester", "Semester 5"),
            "academic_year": u.get("academic_year", "2024-2025"),
            "role": u.get("role", "STUDENT")
        })
    return result

@router.get("/{student_id}")
async def get_student(student_id: str, current_user: dict = Depends(get_current_user)):
    db = get_database()
    user = await db["users"].find_one({"_id": student_id}) or await db["users"].find_one({"student_id": student_id})
    if not user:
        raise HTTPException(status_code=404, detail="Student not found")
    return {
        "student_id": str(user.get("_id")),
        "name": user.get("name"),
        "email": user.get("email"),
        "roll_no": user.get("roll_no", "01"),
        "division": user.get("division", "SE-A"),
        "department": user.get("department", "Computer Department"),
        "semester": user.get("semester", "Semester 5"),
        "academic_year": user.get("academic_year", "2024-2025"),
        "role": user.get("role", "STUDENT")
    }

@router.post("", status_code=201)
async def create_student(data: StudentCreate, current_user: dict = Depends(require_roles(["ADMIN"]))):
    db = get_database()
    existing = await db["users"].find_one({"email": data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Student with this email already exists")
    
    student_id = f"STU-{uuid.uuid4().hex[:6]}"
    doc = {
        "_id": student_id,
        "student_id": student_id,
        "name": data.name,
        "email": data.email,
        "password": get_password_hash(data.password),
        "roll_no": data.roll_no,
        "division": data.division,
        "department": data.department,
        "semester": data.semester,
        "academic_year": data.academic_year,
        "role": data.role
    }
    await db["users"].insert_one(doc)
    return {"success": True, "message": "Student created successfully", "student_id": student_id}

@router.put("/{student_id}")
async def update_student(student_id: str, data: StudentUpdate, current_user: dict = Depends(require_roles(["ADMIN"]))):
    db = get_database()
    update_data = {k: v for k, v in data.dict().items() if v is not None}
    res = await db["users"].update_one({"_id": student_id}, {"$set": update_data})
    return {"success": True, "message": "Student updated successfully"}

@router.delete("/{student_id}")
async def delete_student(student_id: str, current_user: dict = Depends(require_roles(["ADMIN"]))):
    db = get_database()
    await db["users"].delete_one({"_id": student_id})
    return {"success": True, "message": "Student deleted successfully"}
