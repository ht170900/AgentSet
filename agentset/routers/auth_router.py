from fastapi import APIRouter, HTTPException, Depends, Header
from typing import Optional
from pydantic import BaseModel, Field
import secrets
from database import create_user, get_user_by_username, create_session, delete_session, verify_session, get_user_by_id
from utils.security import hash_password, verify_password

router = APIRouter()

class UserAuthRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    password: str = Field(..., min_length=4)

def get_current_user_id(authorization: Optional[str] = Header(None)) -> int:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Authentication token required")
    
    token = authorization.split(" ")[1]
    user_id = verify_session(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Session expired or invalid token")
    
    return user_id

def get_current_user(user_id: int = Depends(get_current_user_id)):
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@router.post("/register")
def register(request: UserAuthRequest):
    # Check if user already exists
    existing = get_user_by_username(request.username)
    if existing:
        raise HTTPException(status_code=400, detail="Username already taken")
    
    # Hash password
    pw_hash, salt = hash_password(request.password)
    user_id = create_user(request.username, pw_hash, salt)
    if not user_id:
        raise HTTPException(status_code=500, detail="Failed to create user")
        
    return {"success": True, "message": "User registered successfully"}

@router.post("/login")
def login(request: UserAuthRequest):
    user = get_user_by_username(request.username)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid username or password")
        
    if not verify_password(request.password, user['password_hash'], user['salt']):
        raise HTTPException(status_code=400, detail="Invalid username or password")
        
    # Generate token
    token = secrets.token_hex(32)
    create_session(user['id'], token)
    
    return {"success": True, "token": token, "username": user['username']}

@router.post("/logout")
def logout(authorization: Optional[str] = Header(None)):
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ")[1]
        delete_session(token)
    return {"success": True, "message": "Logged out successfully"}

@router.get("/me")
def get_me(user_id: int = Depends(get_current_user_id)):
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"username": user['username']}
