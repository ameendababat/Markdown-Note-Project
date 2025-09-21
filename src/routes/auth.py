from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from src.schemas.user import Token, UserCreate, UserResponse
from src.repositories.user import UserRepository
from src.services.auth import AuthService
from src.common.db.connection import get_db


router = APIRouter(prefix='/auth', tags=['authentication'])

@router.post('/register', response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    user_repository = UserRepository(db)
    
    existing_user = user_repository.get_by_email(user.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
        
        # create user
    new_user = user_repository.create(user)
    return new_user


@router.post('/login', response_model=Token)#
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session =Depends(get_db)):
    user_repository = UserRepository(db)
    auth_service = AuthService(user_repository)
    
    user = auth_service.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    return {
        "access_token": user["access_token"],
        "refresh_token": user["refresh_token"],
        "token_type": "bearer"
    }


@router.post('/refresh', response_model=Token) 
async def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    user_repository = UserRepository(db)
    auth_service = AuthService(user_repository)
    
    new_tokens = auth_service.refresh_token(refresh_token)
    print(new_tokens)
    if not new_tokens:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return {
        "access_token": new_tokens["access_token"],
        "refresh_token": new_tokens["refresh_token"],
        "token_type": "bearer"
    }