from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from app.config import settings
from app.database import connect_to_mongo, close_mongo_connection, get_database
from app.security import get_password_hash
from app.routers import auth, students, teachers, subjects, lectures, attendance, dashboard, reports

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("uvicorn")

app = FastAPI(
    title="College Attendance Management System API",
    description="REST backend for Computer Department attendance tracking, dynamic QR codes, analytics, and reports.",
    version="1.0.0"
)

# CORS setup
origins = settings.ALLOWED_ORIGINS.split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow dev origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(students.router)
app.include_router(teachers.router)
app.include_router(subjects.router)
app.include_router(lectures.router)
app.include_router(attendance.router)
app.include_router(dashboard.router)
app.include_router(reports.router)

async def seed_initial_data():
    db = get_database()
    users_col = db["users"]
    subjects_col = db["subjects"]

    # Initial Users
    initial_users = [
        {
            "_id": "ADM-001",
            "name": "System Admin",
            "email": "admin@cas.edu",
            "username": "admin",
            "password": get_password_hash("admin123"),
            "role": "ADMIN",
            "department": "Computer Department"
        },
        {
            "_id": "TCH-001",
            "name": "Prof. Rohit Sharma",
            "email": "prof.rohit@cas.edu",
            "username": "teacher",
            "password": get_password_hash("teacher123"),
            "role": "TEACHER",
            "department": "Computer Department",
            "assigned_subjects": ["STE", "CLC", "OSY"]
        },
        {
            "_id": "STU-001",
            "name": "Aditya Patil",
            "email": "aditya.patil@cas.edu",
            "username": "student",
            "password": get_password_hash("student123"),
            "role": "STUDENT",
            "department": "Computer Department",
            "roll_no": "23",
            "division": "SE-A",
            "semester": "Semester 5",
            "academic_year": "2024-2025"
        },
        {
            "_id": "STU-002",
            "name": "Sakshi More",
            "email": "sakshi.more@cas.edu",
            "username": "cr",
            "password": get_password_hash("cr123"),
            "role": "CR",
            "department": "Computer Department",
            "roll_no": "02",
            "division": "SE-A",
            "semester": "Semester 5",
            "academic_year": "2024-2025"
        }
    ]

    for u in initial_users:
        existing = await users_col.find_one({"email": u["email"]})
        if not existing:
            await users_col.insert_one(u)

    # Initial Subjects
    initial_subjects = [
        {"_id": "STE", "subject_id": "STE", "code": "STE", "name": "Software Engineering", "assigned_teacher_name": "Prof. Rohit Sharma", "enabled": True},
        {"_id": "CLC", "subject_id": "CLC", "code": "CLC", "name": "Cloud Computing", "assigned_teacher_name": "Prof. Rohit Sharma", "enabled": True},
        {"_id": "OSY", "subject_id": "OSY", "code": "OSY", "name": "Operating System", "assigned_teacher_name": "Prof. Rohit Sharma", "enabled": True}
    ]

    for s in initial_subjects:
        existing = await subjects_col.find_one({"code": s["code"]})
        if not existing:
            await subjects_col.insert_one(s)

@app.on_event("startup")
async def startup_event():
    await connect_to_mongo()
    await seed_initial_data()
    logger.info("Application startup completed & database seeded.")

@app.on_event("shutdown")
async def shutdown_event():
    await close_mongo_connection()

@app.get("/")
async def root():
    return {
        "system": "College Attendance Management System API",
        "department": "Computer Department",
        "status": "Online",
        "docs": "/docs"
    }
