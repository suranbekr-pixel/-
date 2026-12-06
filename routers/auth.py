from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import get_db
import models
import schemas
from security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    require_current_user
)

router = APIRouter(tags=["Аутентификация & Колдонуучу"])

@router.post("/auth/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: schemas.UserRegister, db: Session = Depends(get_db)):
    # Check existing email or username
    existing_user = db.query(models.User).filter(
        (models.User.email == user_data.email) | (models.User.username == user_data.username)
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username already exists"
        )

    new_user = models.User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hash_password(user_data.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/auth/login", response_model=schemas.TokenResponse)
def login(login_data: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == login_data.email).first()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Электрондук почта же сырсөз туура эмес"
        )

    access_token = create_access_token(data={"sub": str(user.id), "username": user.username})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})

    return schemas.TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="Bearer"
    )


@router.post("/auth/refresh", response_model=schemas.RefreshTokenResponse)
def refresh_token(token_data: schemas.RefreshTokenRequest, db: Session = Depends(get_db)):
    payload = decode_token(token_data.refresh_token)
    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Туура эмес refresh токен"
        )
    user_id = payload.get("sub")
    user = db.query(models.User).filter(models.User.id == int(user_id)).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Колдонуучу табылган жок")

    new_access_token = create_access_token(data={"sub": str(user.id), "username": user.username})
    return schemas.RefreshTokenResponse(
        access_token=new_access_token,
        token_type="Bearer"
    )


@router.post("/auth/logout")
def logout():
    return {"message": "Logout success"}


@router.get("/users/me", response_model=schemas.UserMeResponse)
def get_user_me(
    current_user: models.User = Depends(require_current_user),
    db: Session = Depends(get_db)
):
    passed_exams = db.query(models.Exam).filter(
        models.Exam.user_id == current_user.id,
        models.Exam.status == "completed"
    ).count()

    avg_score = db.query(func.avg(models.Exam.score)).filter(
        models.Exam.user_id == current_user.id
    ).scalar() or 0.0

    return schemas.UserMeResponse(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        stats=schemas.UserStats(
            passed_exams=passed_exams,
            avg_score=round(float(avg_score), 1)
        )
    )
