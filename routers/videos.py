from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from database import get_db
import models
import schemas
from security import require_current_user

router = APIRouter(tags=["Видеосабактар & Социалдык Функционал"])

@router.get("/videos/", response_model=List[schemas.VideoResponse])
def get_videos(db: Session = Depends(get_db)):
    videos = db.query(models.Video).all()
    return videos


@router.get("/videos/{id}", response_model=schemas.VideoResponse)
def get_video_detail(id: int, db: Session = Depends(get_db)):
    video = db.query(models.Video).filter(models.Video.id == id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Видео табылган жок")

    video.views_count += 1
    db.commit()
    return video


@router.post("/comments", response_model=schemas.CommentResponse)
def create_comment(
    comment_data: schemas.CommentCreate,
    current_user: models.User = Depends(require_current_user),
    db: Session = Depends(get_db)
):
    new_comment = models.Comment(
        user_id=current_user.id,
        question_id=comment_data.question_id,
        video_id=comment_data.video_id,
        text=comment_data.text
    )
    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)
    return new_comment


@router.post("/likes")
def add_like(
    like_data: schemas.LikeCreate,
    current_user: models.User = Depends(require_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(models.Like).filter(models.Like.user_id == current_user.id)
    if like_data.video_id:
        query = query.filter(models.Like.video_id == like_data.video_id)
    elif like_data.question_id:
        query = query.filter(models.Like.question_id == like_data.question_id)
    elif like_data.comment_id:
        query = query.filter(models.Like.comment_id == like_data.comment_id)

    existing_like = query.first()
    if existing_like:
        db.delete(existing_like)
        db.commit()
        return {"status": "unliked"}
    else:
        new_like = models.Like(
            user_id=current_user.id,
            video_id=like_data.video_id,
            question_id=like_data.question_id,
            comment_id=like_data.comment_id
        )
        db.add(new_like)
        db.commit()
        return {"status": "liked"}
