from fastapi import APIRouter, Depends, HTTPException, status, Body
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import JWTError, jwt
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta
from typing import Optional
from loguru import logger
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate, UserResponse
from app.schemas.token import Token, TokenPayload
from app.auth.password import get_password_hash, verify_password
from app.auth.jwt import create_access_token
from app.db.session import get_db

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

SECRET_KEY = "your-secret-key"  # In production, use environment variable
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_create: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user with email and password.
    """
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user_create.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_create.password)
    
    new_user = User(
        email=user_create.email,
        password_hash=hashed_password,
        name=user_create.name,
        role="user",  # Default role
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return UserResponse(
        id=str(new_user.id),
        email=new_user.email,
        name=new_user.name,
        role=new_user.role,
        created_at=new_user.created_at
    )


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    OAuth2 compatible token login, get an access token for future requests.
    """
    # Authenticate user
    user = db.query(User).filter(User.email == form_data.username).first()
    
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    # Create session record
    # (In a real app, you'd store the session in the database)
    
    return Token(
        access_token=access_token,
        token_type="bearer"
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """
    Get current user details based on the JWT token.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenPayload(sub=email)
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.email == token_data.sub).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(
        id=str(user.id),
        email=user.email,
        name=user.name,
        role=user.role,
        created_at=user.created_at
    )


@router.post("/google-oauth")
async def google_oauth(token: str = Body(...), db: Session = Depends(get_db)):
    """
    Authenticate with Google OAuth.
    In a real implementation, you would verify the token with Google.
    """
    # This is a simplified version. In production, you'd:
    # 1. Verify the token with Google
    # 2. Extract user info from the verified token
    # 3. Create/update user record
    # 4. Generate your own JWT token
    
    # For demo purposes, we'll just return a mock success
    return {"message": "Google OAuth login successful"}


@router.post("/github-oauth")
async def github_oauth(code: str = Body(...), db: Session = Depends(get_db)):
    """
    Authenticate with GitHub OAuth.
    In a real implementation, you would exchange the code for an access token.
    """
    # This is a simplified version. In production, you'd:
    # 1. Exchange code for access token with GitHub
    # 2. Use access token to get user info
    # 3. Create/update user record
    # 4. Generate your own JWT token
    
    # For demo purposes, we'll just return a mock success
    return {"message": "GitHub OAuth login successful"}


@router.post("/mobile-otp")
async def mobile_otp(phone: str = Body(...)):
    """
    Send a one-time password to the user's mobile number.
    In a real implementation, you would use an SMS service like Twilio.
    """
    # This is a simplified version. In production, you'd:
    # 1. Generate a random OTP
    # 2. Send it via SMS using a service like Twilio
    # 3. Store the OTP and phone number for verification
    
    # For demo purposes, we'll just return a mock success
    return {"message": f"OTP sent to {phone}"}


class PasswordChangeRequest(BaseModel):
    old_password: str
    new_password: str


@router.post("/change-password", status_code=status.HTTP_200_OK)
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Change the password for the current user.
    """
    # Verify old password
    if not verify_password(password_data.old_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect current password"
        )
    
    # Update password
    hashed_password = get_password_hash(password_data.new_password)
    current_user.password_hash = hashed_password
    db.commit()
    
    return {"message": "Password updated successfully"} 