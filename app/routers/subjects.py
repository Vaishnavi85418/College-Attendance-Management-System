from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas.all_schemas import SubjectSchema, SubjectCreate
from app.database import get_database
from app.dependencies import get_current_user, require_roles

router = APIRouter(prefix="/api/subjects", tags=["Subjects"])

@router.get("")
async def get_subjects(current_user: dict = Depends(get_current_user)):
    db = get_database()
    cursor = db["subjects"].find({})
    subjects = await cursor.to_list(length=100)
    if not subjects:
        # Return default 3 subjects if DB empty
        return [
            {"subject_id": "STE", "code": "STE", "name": "Software Engineering", "assigned_teacher_name": "Prof. Rohit Sharma", "enabled": True},
            {"subject_id": "CLC", "code": "CLC", "name": "Cloud Computing", "assigned_teacher_name": "Prof. Rohit Sharma", "enabled": True},
            {"subject_id": "OSY", "code": "OSY", "name": "Operating System", "assigned_teacher_name": "Prof. Rohit Sharma", "enabled": True}
        ]
    return subjects

@router.get("/{subject_id}")
async def get_subject(subject_id: str, current_user: dict = Depends(get_current_user)):
    db = get_database()
    sub = await db["subjects"].find_one({"code": subject_id}) or await db["subjects"].find_one({"subject_id": subject_id})
    if not sub:
        raise HTTPException(status_code=404, detail="Subject not found")
    return sub

@router.post("", status_code=201)
async def create_subject(data: SubjectCreate, current_user: dict = Depends(require_roles(["ADMIN"]))):
    db = get_database()
    doc = {
        "_id": data.code,
        "subject_id": data.code,
        "code": data.code,
        "name": data.name,
        "assigned_teacher_id": data.assigned_teacher_id,
        "enabled": True
    }
    await db["subjects"].insert_one(doc)
    return {"success": True, "message": "Subject created successfully"}
