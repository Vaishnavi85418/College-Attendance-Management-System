from fastapi import APIRouter, HTTPException, status, Depends
import uuid
from app.schemas.all_schemas import TeacherSchema, TeacherCreate, TeacherUpdate
from app.security import get_password_hash
from app.database import get_database
from app.dependencies import get_current_user, require_roles

router = APIRouter(prefix="/api/teachers", tags=["Teachers"])

@router.get("")
async def get_teachers(current_user: dict = Depends(get_current_user)):
    db = get_database()
    cursor = db["users"].find({"role": "TEACHER"})
    teachers = await cursor.to_list(length=1000)
    
    result = []
    for t in teachers:
        result.append({
            "teacher_id": str(t.get("_id", t.get("id", ""))),
            "name": t.get("name"),
            "email": t.get("email"),
            "department": t.get("department", "Computer Department"),
            "assigned_subjects": t.get("assigned_subjects", ["STE", "CLC", "OSY"]),
            "role": "TEACHER"
        })
    return result

@router.get("/{teacher_id}")
async def get_teacher(teacher_id: str, current_user: dict = Depends(get_current_user)):
    db = get_database()
    t = await db["users"].find_one({"_id": teacher_id, "role": "TEACHER"})
    if not t:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return {
        "teacher_id": str(t.get("_id")),
        "name": t.get("name"),
        "email": t.get("email"),
        "department": t.get("department", "Computer Department"),
        "assigned_subjects": t.get("assigned_subjects", []),
        "role": "TEACHER"
    }

@router.post("", status_code=201)
async def create_teacher(data: TeacherCreate, current_user: dict = Depends(require_roles(["ADMIN"]))):
    db = get_database()
    existing = await db["users"].find_one({"email": data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Teacher with this email already exists")
    
    teacher_id = f"TCH-{uuid.uuid4().hex[:6]}"
    doc = {
        "_id": teacher_id,
        "teacher_id": teacher_id,
        "name": data.name,
        "email": data.email,
        "password": get_password_hash(data.password),
        "department": "Computer Department",
        "assigned_subjects": data.assigned_subjects,
        "role": "TEACHER"
    }
    await db["users"].insert_one(doc)
    return {"success": True, "message": "Teacher created successfully", "teacher_id": teacher_id}

@router.put("/{teacher_id}")
async def update_teacher(teacher_id: str, data: TeacherUpdate, current_user: dict = Depends(require_roles(["ADMIN"]))):
    db = get_database()
    update_data = {k: v for k, v in data.dict().items() if v is not None}
    await db["users"].update_one({"_id": teacher_id}, {"$set": update_data})
    return {"success": True, "message": "Teacher updated successfully"}

@router.delete("/{teacher_id}")
async def delete_teacher(teacher_id: str, current_user: dict = Depends(require_roles(["ADMIN"]))):
    db = get_database()
    await db["users"].delete_one({"_id": teacher_id})
    return {"success": True, "message": "Teacher deleted successfully"}
