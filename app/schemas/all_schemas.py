from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime

# Auth Schemas
class UserRole:
    ADMIN = "ADMIN"
    TEACHER = "TEACHER"
    STUDENT = "STUDENT"
    CR = "CR"

class LoginRequest(BaseModel):
    username_or_email: str
    password: str
    role: Optional[str] = None

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: str  # STUDENT, TEACHER, CR, ADMIN
    roll_no: Optional[str] = None
    division: Optional[str] = "SE-A"
    assigned_subjects: Optional[List[str]] = []
    department: str = "Computer Department"

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

class UserBase(BaseModel):
    name: str
    email: str
    role: str
    department: str = "Computer Department"

class UserCreate(UserBase):
    password: str
    roll_no: Optional[str] = None
    division: Optional[str] = None
    assigned_subjects: Optional[List[str]] = []

# Student Schemas
class StudentSchema(BaseModel):
    student_id: str
    name: str
    email: str
    roll_no: str
    division: str = "SE-A"
    department: str = "Computer Department"
    semester: str = "Semester 5"
    academic_year: str = "2024-2025"
    role: str = "STUDENT"

class StudentCreate(BaseModel):
    name: str
    email: str
    password: str
    roll_no: str
    division: str = "SE-A"
    department: str = "Computer Department"
    semester: str = "Semester 5"
    academic_year: str = "2024-2025"
    role: str = "STUDENT"

class StudentUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    roll_no: Optional[str] = None
    division: Optional[str] = None
    semester: Optional[str] = None
    academic_year: Optional[str] = None

# Teacher Schemas
class TeacherSchema(BaseModel):
    teacher_id: str
    name: str
    email: str
    department: str = "Computer Department"
    assigned_subjects: List[str] = []
    role: str = "TEACHER"

class TeacherCreate(BaseModel):
    name: str
    email: str
    password: str
    assigned_subjects: List[str] = []

class TeacherUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    assigned_subjects: Optional[List[str]] = None

# Subject Schemas
class SubjectSchema(BaseModel):
    subject_id: str
    code: str
    name: str
    assigned_teacher_id: Optional[str] = None
    assigned_teacher_name: Optional[str] = None
    enabled: bool = True

class SubjectCreate(BaseModel):
    code: str
    name: str
    assigned_teacher_id: Optional[str] = None

# Lecture Schemas
class LectureStartRequest(BaseModel):
    subject_id: str
    division: str = "SE-A"
    duration_minutes: int = 60

class LectureSchema(BaseModel):
    lecture_id: str
    subject_id: str
    subject_code: str
    subject_name: str
    teacher_id: str
    teacher_name: str
    department: str = "Computer Department"
    division: str = "SE-A"
    date: str
    start_time: str
    end_time: str
    status: str  # ACTIVE, COMPLETED, EXPIRED
    qr_token: str
    total_students: int = 60
    present_students: int = 0

# QR Scan Schemas
class QRScanRequest(BaseModel):
    qr_token: str

# Attendance Schemas
class AttendanceSchema(BaseModel):
    attendance_id: str
    student_id: str
    student_name: str
    roll_no: str
    division: str
    lecture_id: str
    subject_id: str
    subject_code: str
    subject_name: str
    teacher_id: str
    date: str
    time: str
    status: str  # PRESENT, ABSENT, LATE
    marked_by: str = "QR_SCAN"

class AttendanceUpdate(BaseModel):
    status: str
