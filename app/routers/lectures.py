from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime, timedelta
import uuid
from app.schemas.all_schemas import LectureStartRequest
from app.database import get_database
from app.dependencies import get_current_user, require_roles

router = APIRouter(prefix="/api/lectures", tags=["Lectures"])

@router.post("/start")
async def start_lecture(req: LectureStartRequest, current_user: dict = Depends(require_roles(["TEACHER"]))):
    db = get_database()
    
    subject_map = {
        "STE": "Software Engineering",
        "CLC": "Cloud Computing",
        "OSY": "Operating System"
    }
    subject_name = subject_map.get(req.subject_id.upper(), "Computer Science Subject")
    
    lecture_id = f"LEC-{uuid.uuid4().hex[:8]}"
    qr_token = f"QR-{req.subject_id.upper()}-{uuid.uuid4().hex[:12]}"
    
    now = datetime.now()
    start_time_str = now.strftime("%I:%M %p")
    end_time_dt = now + timedelta(minutes=req.duration_minutes)
    end_time_str = end_time_dt.strftime("%I:%M %p")
    date_str = now.strftime("%Y-%m-%d")
    
    lecture_doc = {
        "_id": lecture_id,
        "lecture_id": lecture_id,
        "subject_id": req.subject_id.upper(),
        "subject_code": req.subject_id.upper(),
        "subject_name": subject_name,
        "teacher_id": str(current_user.get("_id", "1")),
        "teacher_name": current_user.get("name", "Prof. Rohit Sharma"),
        "department": "Computer Department",
        "division": req.division,
        "date": date_str,
        "start_time": start_time_str,
        "end_time": end_time_str,
        "expires_at": end_time_dt.isoformat(),
        "duration_minutes": req.duration_minutes,
        "status": "ACTIVE",
        "qr_token": qr_token,
        "total_students": 60,
        "present_students": 37
    }
    
    # End any previously active lecture by this teacher
    await db["lectures"].update_one(
        {"teacher_id": str(current_user.get("_id")), "status": "ACTIVE"},
        {"$set": {"status": "COMPLETED"}}
    )
    
    await db["lectures"].insert_one(lecture_doc)
    
    return lecture_doc

@router.get("/active")
async def get_active_lecture(current_user: dict = Depends(get_current_user)):
    db = get_database()
    active_lecture = await db["lectures"].find_one({"status": "ACTIVE"})
    
    if not active_lecture:
        # Generate default active lecture for STE if none exists yet
        now = datetime.now()
        active_lecture = {
            "_id": "LEC-DEFAULT-STE",
            "lecture_id": "LEC-DEFAULT-STE",
            "subject_id": "STE",
            "subject_code": "STE",
            "subject_name": "Software Engineering",
            "teacher_id": "TCH-001",
            "teacher_name": "Prof. Rohit Sharma",
            "department": "Computer Department",
            "division": "SE-A",
            "date": now.strftime("%Y-%m-%d"),
            "start_time": "10:00 AM",
            "end_time": "11:00 AM",
            "duration_minutes": 60,
            "status": "ACTIVE",
            "qr_token": "QR-STE-ACTIVE-TOKEN-2026",
            "total_students": 60,
            "present_students": 37
        }
        await db["lectures"].insert_one(active_lecture)
        
    return active_lecture

@router.get("/{lecture_id}")
async def get_lecture(lecture_id: str, current_user: dict = Depends(get_current_user)):
    db = get_database()
    lec = await db["lectures"].find_one({"_id": lecture_id}) or await db["lectures"].find_one({"lecture_id": lecture_id})
    if not lec:
        raise HTTPException(status_code=404, detail="Lecture not found")
    return lec

@router.post("/{lecture_id}/end")
async def end_lecture(lecture_id: str, current_user: dict = Depends(require_roles(["TEACHER", "ADMIN"]))):
    db = get_database()
    await db["lectures"].update_one(
        {"_id": lecture_id},
        {"$set": {"status": "COMPLETED"}}
    )
    return {"success": True, "message": "Lecture ended successfully"}
