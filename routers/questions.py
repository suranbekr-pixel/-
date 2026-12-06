from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from database import get_db
import models
import schemas
from security import require_current_user

router = APIRouter(prefix="/questions", tags=["ПДД Суроолору (Questions)"])

@router.get("", response_model=schemas.QuestionListResponse)
def get_questions(
    category: Optional[str] = Query(None, description="Категория (мисалы: A, B, C)"),
    difficulty: Optional[str] = Query(None, description="Татаалдыгы: easy, medium, advanced"),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(models.Question)
    if category:
        query = query.join(models.Category).filter(models.Category.category_name.ilike(f"%{category}%"))
    if difficulty:
        query = query.filter(models.Question.difficulty == difficulty)

    questions = query.limit(limit).all()

    items = []
    for q in questions:
        items.append(schemas.QuestionResponse(
            id=q.id,
            text=q.text,
            image=q.image_url,
            options=[
                schemas.AnswerOptionResponse(id=opt.id, text=opt.text)
                for opt in q.options
            ]
        ))

    return schemas.QuestionListResponse(items=items)


@router.get("/{id}", response_model=schemas.QuestionDetailResponse)
def get_question_detail(id: int, db: Session = Depends(get_db)):
    q = db.query(models.Question).filter(models.Question.id == id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Суроо табылган жок")

    correct_opt = next((opt for opt in q.options if opt.is_correct), None)

    return schemas.QuestionDetailResponse(
        id=q.id,
        text=q.text,
        explanation=q.explanation,
        correct_option_id=correct_opt.id if correct_opt else None,
        options=[
            schemas.AnswerOptionResponse(id=opt.id, text=opt.text)
            for opt in q.options
        ]
    )


@router.post("/{id}/favorite")
def add_favorite(
    id: int,
    current_user: models.User = Depends(require_current_user),
    db: Session = Depends(get_db)
):
    q = db.query(models.Question).filter(models.Question.id == id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Суроо табылган жок")

    fav = db.query(models.Favorite).filter(
        models.Favorite.user_id == current_user.id,
        models.Favorite.question_id == id
    ).first()

    if fav:
        db.delete(fav)
        db.commit()
        return {"status": "removed"}
    else:
        new_fav = models.Favorite(user_id=current_user.id, question_id=id)
        db.add(new_fav)
        db.commit()
        return {"status": "added"}
