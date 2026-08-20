from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas.all_schemas import LoginRequest, RegisterRequest, TokenResponse
from app.security import verify_password, create_access_token
from app.database import get_database
from app.dependencies import get_current_user

router = APIRouter(prefix="/api/auth", tags=["Auth"])

@router.post("/register")
async def register(req: RegisterRequest):
    db = get_database()
    
    # Check if email already registered
    existing = await db["users"].find_one({"email": req.email})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email is already registered"
        )
    
    user_id = f"USR-{req.role[:3]}-{req.email.split('@')[0]}"
    
    user_doc = {
        "_id": user_id,
        "name": req.name,
        "email": req.email,
        "password": get_password_hash(req.password),
        "role": req.role.upper(),
        "department": req.department,
        "roll_no": req.roll_no or "01",
        "division": req.division or "SE-A",
        "assigned_subjects": req.assigned_subjects or (["STE", "CLC", "OSY"] if req.role.upper() == "TEACHER" else []),
        "semester": "Semester 5",
        "academic_year": "2024-2025"
    }
    
    await db["users"].insert_one(user_doc)
    
    # Auto login token
    token = create_access_token({"sub": user_doc["email"], "role": user_doc["role"], "id": user_id})
    
    user_info = {
        "id": user_id,
        "name": user_doc["name"],
        "email": user_doc["email"],
        "role": user_doc["role"],
        "department": user_doc["department"],
        "roll_no": user_doc["roll_no"],
        "division": user_doc["division"],
        "assigned_subjects": user_doc["assigned_subjects"]
    }
    
    return {
        "success": True,
        "message": f"Account created successfully as {req.role}",
        "access_token": token,
        "token_type": "bearer",
        "user": user_info
    }

@router.post("/login")
async def login(req: LoginRequest):
    db = get_database()
    # Search by email or username
    user = await db["users"].find_one({"email": req.username_or_email})
    if not user:
        user = await db["users"].find_one({"username": req.username_or_email})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not verify_password(req.password, user.get("password", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Check role if specified
    if req.role and user.get("role") != req.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"User is not registered as {req.role}"
        )

    token = create_access_token({"sub": user["email"], "role": user["role"], "id": user.get("_id")})
    
    # Return user info without password
    user_info = {
        "id": user.get("_id", "1"),
        "name": user.get("name"),
        "email": user.get("email"),
        "role": user.get("role"),
        "department": user.get("department", "Computer Department"),
        "roll_no": user.get("roll_no", ""),
        "division": user.get("division", ""),
        "assigned_subjects": user.get("assigned_subjects", [])
    }
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user_info
    }

@router.post("/logout")
async def logout(current_user: dict = Depends(get_current_user)):
    return {"success": True, "message": "Successfully logged out"}

@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    user_info = {
        "id": current_user.get("_id", "1"),
        "name": current_user.get("name"),
        "email": current_user.get("email"),
        "role": current_user.get("role"),
        "department": current_user.get("department", "Computer Department"),
        "roll_no": current_user.get("roll_no", ""),
        "division": current_user.get("division", ""),
        "assigned_subjects": current_user.get("assigned_subjects", [])
    }
    return user_info
