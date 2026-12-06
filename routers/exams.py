from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.sql.expression import func
from datetime import datetime
from database import get_db
import models
import schemas
from security import get_current_user
from typing import Optional

router = APIRouter(prefix="/exams", tags=["Экзамендер (Exams)"])

@router.post("/start", response_model=schemas.ExamStartResponse)
def start_exam(
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(get_current_user)
):
    # Fetch 20 random questions
    questions = db.query(models.Question).order_by(func.random()).limit(20).all()
    if not questions:
        # Fallback to all questions if less than 20
        questions = db.query(models.Question).all()

    new_exam = models.Exam(
        user_id=current_user.id if current_user else None,
        total_questions=len(questions),
        score=0,
        status="in_progress",
        started_at=datetime.utcnow()
    )
    db.add(new_exam)
    db.commit()
    db.refresh(new_exam)

    q_items = []
    for q in questions:
        q_items.append(schemas.QuestionResponse(
            id=q.id,
            text=q.text,
            image=q.image_url,
            options=[
                schemas.AnswerOptionResponse(id=opt.id, text=opt.text)
                for opt in q.options
            ]
        ))

    return schemas.ExamStartResponse(
        exam_id=new_exam.id,
        total_questions=new_exam.total_questions,
        questions=q_items
    )


@router.post("/{id}/answer", response_model=schemas.ExamAnswerResponse)
def answer_exam_question(
    id: int,
    answer_data: schemas.ExamAnswerRequest,
    db: Session = Depends(get_db)
):
    exam = db.query(models.Exam).filter(models.Exam.id == id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Экзамен табылган жок")
    if exam.status != "in_progress":
        raise HTTPException(status_code=400, detail="Экзамен буга чейин аяктаган")

    option = db.query(models.AnswerOption).filter(
        models.AnswerOption.id == answer_data.chosen_option_id,
        models.AnswerOption.question_id == answer_data.question_id
    ).first()

    if not option:
        raise HTTPException(status_code=404, detail="Жооп варианты табылган жок")

    is_correct = bool(option.is_correct)
    if is_correct:
        exam.score += 1
        db.commit()

    question = db.query(models.Question).filter(models.Question.id == answer_data.question_id).first()
    explanation = question.explanation if question else None

    return schemas.ExamAnswerResponse(
        is_correct=is_correct,
        explanation=explanation
    )


@router.post("/{id}/finish", response_model=schemas.ExamFinishResponse)
def finish_exam(id: int, db: Session = Depends(get_db)):
    exam = db.query(models.Exam).filter(models.Exam.id == id).first()
    if not exam:
        raise HTTPException(status_code=404, detail="Экзамен табылган жок")

    exam.finished_at = datetime.utcnow()
    # Passing score is 18 out of 20 (90%)
    passing_threshold = max(int(exam.total_questions * 0.9), 1)
    is_passed = exam.score >= passing_threshold
    exam.status = "completed" if is_passed else "failed"

    db.commit()

    return schemas.ExamFinishResponse(
        exam_id=exam.id,
        score=exam.score,
        total=exam.total_questions,
        is_passed=is_passed,
        status=exam.status
    )
